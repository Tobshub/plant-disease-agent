from __future__ import annotations

import argparse
import csv
import json
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np
from PIL import Image

from training.train import (
    TorchImageDataset,
    build_model,
    build_transforms,
    find_image_column,
    load_json,
    resolve_device,
    set_seed,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Evaluate the best MobileNetV3-Small checkpoint on the untouched test split."
    )
    parser.add_argument("--config-file", type=Path, default=Path("data/training_config.json"))
    parser.add_argument(
        "--checkpoint",
        type=Path,
        default=Path("artifacts/training/best_model_weights.pt"),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("artifacts/evaluation"),
    )
    parser.add_argument("--device", choices=("auto", "cuda", "cpu", "mps"), default="auto")
    parser.add_argument("--batch-size", type=int, default=None)
    parser.add_argument("--num-workers", type=int, default=None)
    parser.add_argument("--no-amp", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--max-batches", type=int, default=None, help="Evaluate only N batches for a smoke test")
    return parser.parse_args()


def validate_inputs(config: Mapping[str, Any], checkpoint_path: Path) -> None:
    for key in ("dataset_path", "labels_path", "image_size", "batch_size", "random_seed"):
        if key not in config:
            raise ValueError(f"Training config is missing required key: {key}")
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")


def prepare_output_dir(path: Path, overwrite: bool) -> None:
    if path.exists() and any(path.iterdir()):
        if not overwrite:
            raise FileExistsError(f"Evaluation output exists at {path}. Use --overwrite.")
        import shutil

        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def make_test_loader(dataset_dict: Any, config: Mapping[str, Any], device: Any, batch_size: int, num_workers: int) -> tuple[Any, str]:
    from torch.utils.data import DataLoader

    if "test" not in dataset_dict:
        raise RuntimeError("Prepared dataset does not contain a test split")
    image_column = find_image_column(dataset_dict["test"])
    _, eval_transform = build_transforms(int(config["image_size"]))
    test_dataset = TorchImageDataset(dataset_dict["test"], image_column, eval_transform)
    loader = DataLoader(
        test_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=device.type == "cuda",
        persistent_workers=num_workers > 0,
    )
    return loader, image_column


def top_k_accuracy(probabilities: np.ndarray, targets: np.ndarray, k: int) -> float:
    if probabilities.ndim != 2:
        raise ValueError("probabilities must have shape [samples, classes]")
    if len(targets) != len(probabilities):
        raise ValueError("targets and probabilities must contain the same number of samples")
    k = min(k, probabilities.shape[1])
    top_k = np.argpartition(probabilities, -k, axis=1)[:, -k:]
    return float(np.mean(np.any(top_k == targets[:, None], axis=1)))


def run_inference(model: Any, loader: Any, device: Any, amp_enabled: bool, max_batches: int | None = None) -> dict[str, Any]:
    import torch

    model.eval()
    targets: list[int] = []
    predictions: list[int] = []
    probability_batches: list[np.ndarray] = []
    inference_seconds = 0.0

    with torch.no_grad():
        for batch_index, (images, labels) in enumerate(loader):
            if max_batches is not None and batch_index >= max_batches:
                break
            images = images.to(device, non_blocking=True)
            start = time.perf_counter()
            with torch.autocast(
                device_type=device.type,
                dtype=torch.float16,
                enabled=amp_enabled,
            ):
                logits = model(images)
                probabilities = torch.softmax(logits, dim=1)
            if device.type == "cuda":
                torch.cuda.synchronize()
            inference_seconds += time.perf_counter() - start

            probability_batches.append(probabilities.float().cpu().numpy())
            predictions.extend(probabilities.argmax(dim=1).cpu().tolist())
            targets.extend(labels.tolist())

    if not targets:
        raise RuntimeError("No test samples were evaluated")
    return {
        "targets": np.asarray(targets, dtype=np.int64),
        "predictions": np.asarray(predictions, dtype=np.int64),
        "probabilities": np.concatenate(probability_batches, axis=0),
        "inference_seconds": inference_seconds,
    }


def compute_metrics(targets: np.ndarray, predictions: np.ndarray, probabilities: np.ndarray, classes: list[str]) -> tuple[dict[str, Any], list[dict[str, Any]], np.ndarray]:
    from sklearn.metrics import (
        accuracy_score,
        classification_report,
        confusion_matrix,
        f1_score,
        precision_score,
        recall_score,
    )

    class_ids = list(range(len(classes)))
    report = classification_report(
        targets,
        predictions,
        labels=class_ids,
        target_names=classes,
        output_dict=True,
        zero_division=0,
    )
    per_class: list[dict[str, Any]] = []
    for class_id, class_name in enumerate(classes):
        row = report[class_name]
        per_class.append(
            {
                "class_id": class_id,
                "label": class_name,
                "precision": float(row["precision"]),
                "recall": float(row["recall"]),
                "f1": float(row["f1-score"]),
                "support": int(row["support"]),
            }
        )

    metrics = {
        "samples": int(len(targets)),
        "accuracy": float(accuracy_score(targets, predictions)),
        "top_3_accuracy": top_k_accuracy(probabilities, targets, 3),
        "macro_precision": float(precision_score(targets, predictions, labels=class_ids, average="macro", zero_division=0)),
        "macro_recall": float(recall_score(targets, predictions, labels=class_ids, average="macro", zero_division=0)),
        "macro_f1": float(f1_score(targets, predictions, labels=class_ids, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(targets, predictions, labels=class_ids, average="weighted", zero_division=0)),
    }
    matrix = confusion_matrix(targets, predictions, labels=class_ids)
    return metrics, per_class, matrix


def save_confusion_matrix(matrix: np.ndarray, classes: list[str], path: Path, normalized: bool = False) -> None:
    import matplotlib.pyplot as plt

    values = matrix.astype(np.float64)
    if normalized:
        row_totals = values.sum(axis=1, keepdims=True)
        values = np.divide(values, row_totals, out=np.zeros_like(values), where=row_totals != 0)

    size = max(10, len(classes) * 0.8)
    fig, ax = plt.subplots(figsize=(size, size))
    image = ax.imshow(values)
    fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04)
    ax.set(
        xticks=np.arange(len(classes)),
        yticks=np.arange(len(classes)),
        xticklabels=classes,
        yticklabels=classes,
        xlabel="Predicted label",
        ylabel="True label",
        title="Normalized confusion matrix" if normalized else "Confusion matrix",
    )
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
    threshold = values.max() / 2 if values.size else 0
    for row in range(values.shape[0]):
        for column in range(values.shape[1]):
            text = f"{values[row, column]:.2f}" if normalized else str(int(values[row, column]))
            ax.text(column, row, text, ha="center", va="center", color="white" if values[row, column] > threshold else "black", fontsize=7)
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def save_per_class_csv(rows: list[dict[str, Any]], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["class_id", "label", "precision", "recall", "f1", "support"])
        writer.writeheader()
        writer.writerows(rows)


def save_predictions_csv(result: Mapping[str, Any], classes: list[str], path: Path) -> None:
    targets = result["targets"]
    predictions = result["predictions"]
    probabilities = result["probabilities"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        fields = [
            "row_index", "true_id", "true_label", "predicted_id", "predicted_label",
            "predicted_confidence", "correct", "top_3_labels", "top_3_confidences",
        ]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for index, (true_id, predicted_id, probs) in enumerate(zip(targets, predictions, probabilities)):
            top_ids = np.argsort(probs)[::-1][:3]
            writer.writerow(
                {
                    "row_index": index,
                    "true_id": int(true_id),
                    "true_label": classes[int(true_id)],
                    "predicted_id": int(predicted_id),
                    "predicted_label": classes[int(predicted_id)],
                    "predicted_confidence": float(probs[int(predicted_id)]),
                    "correct": bool(true_id == predicted_id),
                    "top_3_labels": "|".join(classes[int(i)] for i in top_ids),
                    "top_3_confidences": "|".join(f"{float(probs[int(i)]):.8f}" for i in top_ids),
                }
            )


def load_checkpoint_model(checkpoint_path: Path, device: Any, fallback_config: Mapping[str, Any], fallback_labels: Mapping[str, Any]) -> tuple[Any, dict[str, Any], dict[str, Any], dict[str, Any]]:
    import torch

    checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=False)
    if "model_state_dict" not in checkpoint:
        raise ValueError(f"Checkpoint {checkpoint_path} has no model_state_dict")
    config = dict(checkpoint.get("config") or fallback_config)
    labels = dict(checkpoint.get("labels") or fallback_labels)
    classes = labels.get("classes")
    if not isinstance(classes, list) or not classes:
        raise ValueError("Checkpoint labels must contain a non-empty classes array")
    model = build_model(len(classes), pretrained=False)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.to(device)
    return model, config, labels, checkpoint


def main() -> None:
    args = parse_args()
    training_config = load_json(args.config_file)
    validate_inputs(training_config, args.checkpoint)
    labels = load_json(Path(training_config["labels_path"]))
    prepare_output_dir(args.output_dir, args.overwrite)

    set_seed(int(training_config["random_seed"]))
    device = resolve_device(args.device)
    amp_enabled = device.type == "cuda" and not args.no_amp

    from datasets import load_from_disk

    model, checkpoint_config, checkpoint_labels, checkpoint = load_checkpoint_model(
        args.checkpoint, device, training_config, labels
    )
    classes = checkpoint_labels["classes"]
    dataset_path = Path(checkpoint_config.get("dataset_path", training_config["dataset_path"]))
    if not dataset_path.exists():
        raise FileNotFoundError(f"Prepared dataset not found: {dataset_path}")
    dataset = load_from_disk(str(dataset_path))

    batch_size = args.batch_size or int(checkpoint_config.get("batch_size", training_config["batch_size"]))
    num_workers = args.num_workers if args.num_workers is not None else int(checkpoint_config.get("num_workers", 2))
    loader, image_column = make_test_loader(dataset, checkpoint_config, device, batch_size, num_workers)
    print(
        f"Evaluating {len(dataset['test']):,} test images from column '{image_column}' "
        f"on {device} with batch size {batch_size}"
    )

    result = run_inference(model, loader, device, amp_enabled, args.max_batches)
    metrics, per_class, matrix = compute_metrics(
        result["targets"], result["predictions"], result["probabilities"], classes
    )
    metrics.update(
        {
            "checkpoint": str(args.checkpoint),
            "device": str(device),
            "mixed_precision": amp_enabled,
            "batch_size": batch_size,
            "inference_seconds": float(result["inference_seconds"]),
            "milliseconds_per_image": float(result["inference_seconds"] * 1000 / metrics["samples"]),
            "best_validation_macro_f1": checkpoint.get("best_macro_f1"),
        }
    )

    report = {
        "metrics": metrics,
        "per_class": per_class,
        "classes": classes,
        "config": checkpoint_config,
    }
    (args.output_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    (args.output_dir / "evaluation_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    np.savetxt(args.output_dir / "confusion_matrix.csv", matrix, delimiter=",", fmt="%d")
    save_per_class_csv(per_class, args.output_dir / "per_class_metrics.csv")
    save_predictions_csv(result, classes, args.output_dir / "predictions.csv")
    save_confusion_matrix(matrix, classes, args.output_dir / "confusion_matrix.png", normalized=False)
    save_confusion_matrix(matrix, classes, args.output_dir / "confusion_matrix_normalized.png", normalized=True)

    print(
        f"Test accuracy: {metrics['accuracy']:.4f} | macro F1: {metrics['macro_f1']:.4f} | "
        f"top-3 accuracy: {metrics['top_3_accuracy']:.4f}"
    )
    print(f"Evaluation artifacts saved to: {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
