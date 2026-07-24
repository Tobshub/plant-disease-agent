from __future__ import annotations

import argparse
import csv
import json
import math
import random
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping

import numpy as np
from PIL import Image

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Train and fine-tune MobileNetV3-Small on the prepared plant disease dataset."
    )
    parser.add_argument("--config-file", type=Path, default=Path("data/training_config.json"))
    parser.add_argument("--resume", type=Path, default=None, help="Resume from a last_checkpoint.pt file")
    parser.add_argument("--overwrite", action="store_true", help="Replace an existing output directory")
    parser.add_argument("--device", choices=("auto", "cuda", "cpu", "mps"), default="auto")
    parser.add_argument("--no-amp", action="store_true", help="Disable automatic mixed precision")
    parser.add_argument("--dry-run", action="store_true", help="Train one batch per phase for a pipeline check")
    return parser.parse_args()


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"JSON file not found: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return payload


def validate_config(config: Mapping[str, Any]) -> None:
    required = (
        "dataset_path",
        "labels_path",
        "output_dir",
        "model_name",
        "image_size",
        "batch_size",
        "head_epochs",
        "head_learning_rate",
        "finetune_epochs",
        "finetune_learning_rate",
        "weight_decay",
        "early_stopping_patience",
        "random_seed",
    )
    missing = [key for key in required if key not in config]
    if missing:
        raise ValueError(f"Training config is missing required keys: {missing}")
    if config["model_name"] != "mobilenet_v3_small":
        raise ValueError("This prototype currently supports only mobilenet_v3_small")
    for key in ("image_size", "batch_size", "head_epochs", "finetune_epochs"):
        if int(config[key]) < 1:
            raise ValueError(f"{key} must be at least 1")
    if int(config["early_stopping_patience"]) < 0:
        raise ValueError("early_stopping_patience cannot be negative")


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    import torch

    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark = True


def resolve_device(requested: str) -> Any:
    import torch

    if requested == "cuda":
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA was requested but is unavailable")
        return torch.device("cuda")
    if requested == "mps":
        if not getattr(torch.backends, "mps", None) or not torch.backends.mps.is_available():
            raise RuntimeError("MPS was requested but is unavailable")
        return torch.device("mps")
    if requested == "cpu":
        return torch.device("cpu")
    if torch.cuda.is_available():
        return torch.device("cuda")
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def find_image_column(dataset: Any) -> str:
    from datasets import Image as HFImage

    for name, feature in dataset.features.items():
        if isinstance(feature, HFImage):
            return name
    for candidate in ("image", "img", "photo", "leaf_image"):
        if candidate in dataset.column_names:
            return candidate
    raise RuntimeError("Could not determine the image column in the prepared dataset")


def build_transforms(image_size: int) -> tuple[Any, Any]:
    from torchvision import transforms

    train_transform = transforms.Compose(
        [
            transforms.RandomResizedCrop(image_size, scale=(0.70, 1.0)),
            transforms.RandomHorizontalFlip(),
            transforms.RandomRotation(15),
            transforms.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.10),
            transforms.ToTensor(),
            transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
        ]
    )
    eval_transform = transforms.Compose(
        [
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
            transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
        ]
    )
    return train_transform, eval_transform


class TorchImageDataset:
    def __init__(self, dataset: Any, image_column: str, transform: Any) -> None:
        self.dataset = dataset
        self.image_column = image_column
        self.transform = transform

    def __len__(self) -> int:
        return len(self.dataset)

    def __getitem__(self, index: int) -> tuple[Any, int]:
        row = self.dataset[index]
        image = row[self.image_column]
        if not isinstance(image, Image.Image):
            raise TypeError(f"Expected PIL image at row {index}; received {type(image)!r}")
        image = image.convert("RGB")
        return self.transform(image), int(row["label_id"])


def create_loaders(dataset_dict: Any, config: Mapping[str, Any], device: Any) -> tuple[Any, Any, str]:
    from torch.utils.data import DataLoader

    image_column = find_image_column(dataset_dict["train"])
    train_transform, eval_transform = build_transforms(int(config["image_size"]))
    train_dataset = TorchImageDataset(dataset_dict["train"], image_column, train_transform)
    validation_dataset = TorchImageDataset(
        dataset_dict["validation"], image_column, eval_transform
    )
    common = {
        "batch_size": int(config["batch_size"]),
        "num_workers": int(config.get("num_workers", 2)),
        "pin_memory": device.type == "cuda",
        "persistent_workers": int(config.get("num_workers", 2)) > 0,
    }
    train_loader = DataLoader(train_dataset, shuffle=True, **common)
    validation_loader = DataLoader(validation_dataset, shuffle=False, **common)
    return train_loader, validation_loader, image_column


def build_model(num_classes: int, pretrained: bool) -> Any:
    import torch.nn as nn
    from torchvision.models import MobileNet_V3_Small_Weights, mobilenet_v3_small

    weights = MobileNet_V3_Small_Weights.DEFAULT if pretrained else None
    model = mobilenet_v3_small(weights=weights)
    in_features = model.classifier[-1].in_features
    model.classifier[-1] = nn.Linear(in_features, num_classes)
    return model


def set_head_training(model: Any) -> None:
    for parameter in model.parameters():
        parameter.requires_grad = False
    for parameter in model.classifier.parameters():
        parameter.requires_grad = True


def set_full_training(model: Any) -> None:
    for parameter in model.parameters():
        parameter.requires_grad = True


def compute_class_weights(labels: Iterable[int], num_classes: int) -> list[float]:
    counts = Counter(int(label) for label in labels)
    total = sum(counts.values())
    weights = []
    for class_id in range(num_classes):
        count = counts.get(class_id, 0)
        if count == 0:
            raise ValueError(f"Training split contains no examples for class {class_id}")
        weights.append(total / (num_classes * count))
    mean = sum(weights) / len(weights)
    return [weight / mean for weight in weights]


def classification_metrics(targets: list[int], predictions: list[int], num_classes: int) -> dict[str, Any]:
    from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

    return {
        "accuracy": float(accuracy_score(targets, predictions)),
        "macro_precision": float(
            precision_score(targets, predictions, labels=list(range(num_classes)), average="macro", zero_division=0)
        ),
        "macro_recall": float(
            recall_score(targets, predictions, labels=list(range(num_classes)), average="macro", zero_division=0)
        ),
        "macro_f1": float(
            f1_score(targets, predictions, labels=list(range(num_classes)), average="macro", zero_division=0)
        ),
    }


def run_epoch(
    model: Any,
    loader: Any,
    criterion: Any,
    device: Any,
    optimizer: Any | None,
    scaler: Any | None,
    amp_enabled: bool,
    num_classes: int,
    max_batches: int | None = None,
) -> dict[str, Any]:
    import torch

    training = optimizer is not None
    model.train(training)
    total_loss = 0.0
    total_samples = 0
    targets: list[int] = []
    predictions: list[int] = []
    start = time.perf_counter()

    context = torch.enable_grad if training else torch.no_grad
    with context():
        for batch_index, (images, labels) in enumerate(loader):
            if max_batches is not None and batch_index >= max_batches:
                break
            images = images.to(device, non_blocking=True)
            labels = labels.to(device, non_blocking=True)
            if training:
                optimizer.zero_grad(set_to_none=True)

            with torch.autocast(
                device_type=device.type,
                dtype=torch.float16,
                enabled=amp_enabled,
            ):
                logits = model(images)
                loss = criterion(logits, labels)

            if training:
                if scaler is not None and amp_enabled:
                    scaler.scale(loss).backward()
                    scaler.step(optimizer)
                    scaler.update()
                else:
                    loss.backward()
                    optimizer.step()

            batch_size = labels.size(0)
            total_loss += float(loss.detach().item()) * batch_size
            total_samples += batch_size
            predictions.extend(logits.argmax(dim=1).detach().cpu().tolist())
            targets.extend(labels.detach().cpu().tolist())

    if total_samples == 0:
        raise RuntimeError("No samples were processed during an epoch")
    metrics = classification_metrics(targets, predictions, num_classes)
    metrics["loss"] = total_loss / total_samples
    metrics["samples"] = total_samples
    metrics["seconds"] = time.perf_counter() - start
    return metrics


@dataclass
class TrainingState:
    phase: str = "head"
    epoch_in_phase: int = 0
    global_epoch: int = 0
    best_macro_f1: float = -math.inf
    epochs_without_improvement: int = 0


def checkpoint_payload(
    model: Any,
    optimizer: Any,
    scheduler: Any,
    scaler: Any,
    state: TrainingState,
    config: Mapping[str, Any],
    labels: Mapping[str, Any],
    history: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "model_state_dict": model.state_dict(),
        "optimizer_state_dict": optimizer.state_dict(),
        "scheduler_state_dict": scheduler.state_dict() if scheduler is not None else None,
        "scaler_state_dict": scaler.state_dict() if scaler is not None else None,
        "training_state": state.__dict__,
        "config": dict(config),
        "labels": dict(labels),
        "history": history,
    }


def write_history(output_dir: Path, history: list[dict[str, Any]]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "history.json").write_text(json.dumps(history, indent=2), encoding="utf-8")
    if not history:
        return
    fields = list(history[0].keys())
    with (output_dir / "history.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(history)


def train_phase(
    *,
    phase: str,
    model: Any,
    train_loader: Any,
    validation_loader: Any,
    criterion: Any,
    device: Any,
    epochs: int,
    learning_rate: float,
    weight_decay: float,
    patience: int,
    amp_enabled: bool,
    output_dir: Path,
    config: Mapping[str, Any],
    labels: Mapping[str, Any],
    state: TrainingState,
    history: list[dict[str, Any]],
    dry_run: bool,
) -> tuple[TrainingState, list[dict[str, Any]]]:
    import torch

    optimizer = torch.optim.AdamW(
        (p for p in model.parameters() if p.requires_grad),
        lr=learning_rate,
        weight_decay=weight_decay,
    )
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="max", factor=0.5, patience=1, min_lr=1e-7
    )
    scaler = torch.amp.GradScaler("cuda", enabled=amp_enabled and device.type == "cuda")
    num_classes = len(labels["classes"])
    state.phase = phase
    state.epoch_in_phase = 0
    state.epochs_without_improvement = 0

    for epoch_index in range(epochs):
        state.epoch_in_phase = epoch_index + 1
        state.global_epoch += 1
        train_metrics = run_epoch(
            model, train_loader, criterion, device, optimizer, scaler, amp_enabled,
            num_classes, max_batches=1 if dry_run else None,
        )
        validation_metrics = run_epoch(
            model, validation_loader, criterion, device, None, None, amp_enabled,
            num_classes, max_batches=1 if dry_run else None,
        )
        scheduler.step(validation_metrics["macro_f1"])
        row = {
            "global_epoch": state.global_epoch,
            "phase": phase,
            "phase_epoch": state.epoch_in_phase,
            "learning_rate": optimizer.param_groups[0]["lr"],
            **{f"train_{key}": value for key, value in train_metrics.items()},
            **{f"validation_{key}": value for key, value in validation_metrics.items()},
        }
        history.append(row)

        improved = validation_metrics["macro_f1"] > state.best_macro_f1 + 1e-6
        if improved:
            state.best_macro_f1 = validation_metrics["macro_f1"]
            state.epochs_without_improvement = 0
            torch.save(
                checkpoint_payload(model, optimizer, scheduler, scaler, state, config, labels, history),
                output_dir / "best_model.pt",
            )
        else:
            state.epochs_without_improvement += 1

        torch.save(
            checkpoint_payload(model, optimizer, scheduler, scaler, state, config, labels, history),
            output_dir / "last_checkpoint.pt",
        )
        write_history(output_dir, history)
        print(
            f"[{phase}] epoch {epoch_index + 1}/{epochs} | "
            f"train loss {train_metrics['loss']:.4f}, f1 {train_metrics['macro_f1']:.4f} | "
            f"val loss {validation_metrics['loss']:.4f}, f1 {validation_metrics['macro_f1']:.4f}, "
            f"acc {validation_metrics['accuracy']:.4f}"
        )
        if dry_run:
            break
        if patience > 0 and state.epochs_without_improvement >= patience:
            print(f"Early stopping {phase} phase after {state.epoch_in_phase} epochs")
            break
    return state, history


def main() -> None:
    args = parse_args()
    config = load_json(args.config_file)
    validate_config(config)

    dataset_path = Path(config["dataset_path"])
    labels_path = Path(config["labels_path"])
    output_dir = Path(config["output_dir"])
    if not dataset_path.exists():
        raise FileNotFoundError(f"Prepared dataset not found: {dataset_path}")
    labels = load_json(labels_path)
    classes = labels.get("classes")
    if not isinstance(classes, list) or not classes:
        raise ValueError(f"{labels_path} must contain a non-empty classes array")

    if output_dir.exists() and any(output_dir.iterdir()) and not (args.overwrite or args.resume):
        raise FileExistsError(
            f"Training output already exists at {output_dir}. Use --overwrite or --resume."
        )
    if args.overwrite and output_dir.exists():
        import shutil

        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "training_config.json").write_text(
        json.dumps(config, indent=2), encoding="utf-8"
    )
    (output_dir / "labels.json").write_text(json.dumps(labels, indent=2), encoding="utf-8")

    seed = int(config["random_seed"])
    set_seed(seed)
    device = resolve_device(args.device)
    amp_enabled = device.type == "cuda" and not args.no_amp
    print(f"Device: {device}; mixed precision: {amp_enabled}")

    from datasets import load_from_disk
    import torch
    import torch.nn as nn

    dataset = load_from_disk(str(dataset_path))
    required_splits = {"train", "validation"}
    if not required_splits.issubset(dataset.keys()):
        raise RuntimeError(f"Dataset must contain {sorted(required_splits)} splits")
    train_loader, validation_loader, image_column = create_loaders(dataset, config, device)
    print(
        f"Loaded {len(dataset['train']):,} train and {len(dataset['validation']):,} validation images "
        f"from column '{image_column}'"
    )

    model = build_model(len(classes), bool(config.get("pretrained", True))).to(device)
    class_weights = compute_class_weights(dataset["train"]["label_id"], len(classes))
    criterion = nn.CrossEntropyLoss(
        weight=torch.tensor(class_weights, dtype=torch.float32, device=device)
    )
    state = TrainingState()
    history: list[dict[str, Any]] = []

    if args.resume:
        checkpoint = torch.load(args.resume, map_location=device, weights_only=False)
        model.load_state_dict(checkpoint["model_state_dict"])
        state = TrainingState(**checkpoint.get("training_state", {}))
        history = checkpoint.get("history", [])
        print(
            "Loaded model weights and history from checkpoint. "
            "Training restarts at the beginning of the configured phase schedule."
        )

    set_head_training(model)
    state, history = train_phase(
        phase="head",
        model=model,
        train_loader=train_loader,
        validation_loader=validation_loader,
        criterion=criterion,
        device=device,
        epochs=int(config["head_epochs"]),
        learning_rate=float(config["head_learning_rate"]),
        weight_decay=float(config["weight_decay"]),
        patience=int(config["early_stopping_patience"]),
        amp_enabled=amp_enabled,
        output_dir=output_dir,
        config=config,
        labels=labels,
        state=state,
        history=history,
        dry_run=args.dry_run,
    )

    if not args.dry_run:
        best_checkpoint = torch.load(output_dir / "best_model.pt", map_location=device, weights_only=False)
        model.load_state_dict(best_checkpoint["model_state_dict"])
    set_full_training(model)
    state.epochs_without_improvement = 0
    state, history = train_phase(
        phase="finetune",
        model=model,
        train_loader=train_loader,
        validation_loader=validation_loader,
        criterion=criterion,
        device=device,
        epochs=int(config["finetune_epochs"]),
        learning_rate=float(config["finetune_learning_rate"]),
        weight_decay=float(config["weight_decay"]),
        patience=int(config["early_stopping_patience"]),
        amp_enabled=amp_enabled,
        output_dir=output_dir,
        config=config,
        labels=labels,
        state=state,
        history=history,
        dry_run=args.dry_run,
    )

    best_checkpoint = torch.load(output_dir / "best_model.pt", map_location="cpu", weights_only=False)
    torch.save(
        {
            "model_state_dict": best_checkpoint["model_state_dict"],
            "config": config,
            "labels": labels,
            "best_macro_f1": best_checkpoint["training_state"]["best_macro_f1"],
        },
        output_dir / "best_model_weights.pt",
    )
    print(f"Training complete. Best validation macro F1: {state.best_macro_f1:.4f}")
    print(f"Artifacts saved to: {output_dir.resolve()}")


if __name__ == "__main__":
    main()
