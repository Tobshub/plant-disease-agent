from __future__ import annotations

import argparse
import json
import math
import shutil
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np

from training.train import (
    TorchImageDataset,
    build_model,
    build_transforms,
    find_image_column,
    load_json,
    set_seed,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Export the best MobileNetV3-Small checkpoint to ONNX and verify "
            "PyTorch/ONNX Runtime output parity."
        )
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
        default=Path("artifacts/onnx_export"),
    )
    parser.add_argument(
        "--model-output",
        type=Path,
        default=None,
        help="Optional ONNX output path. Defaults to OUTPUT_DIR/plant_disease_fp32.onnx.",
    )
    parser.add_argument(
        "--verification-samples",
        type=int,
        default=50,
        help="Number of prepared test images used for PyTorch/ONNX parity checks.",
    )
    parser.add_argument("--opset", type=int, default=17)
    parser.add_argument("--atol", type=float, default=1e-4)
    parser.add_argument("--rtol", type=float, default=1e-3)
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args()


def prepare_output_dir(path: Path, overwrite: bool) -> None:
    if path.exists() and any(path.iterdir()):
        if not overwrite:
            raise FileExistsError(f"Export output exists at {path}. Use --overwrite.")
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def validate_inputs(
    config: Mapping[str, Any],
    checkpoint_path: Path,
    verification_samples: int,
    opset: int,
) -> None:
    required = ("dataset_path", "labels_path", "image_size", "random_seed")
    for key in required:
        if key not in config:
            raise ValueError(f"Training config is missing required key: {key}")
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")
    if verification_samples < 1:
        raise ValueError("verification_samples must be at least 1")
    if opset < 13:
        raise ValueError("opset must be at least 13")


def load_checkpoint_model(
    checkpoint_path: Path,
    fallback_config: Mapping[str, Any],
    fallback_labels: Mapping[str, Any],
) -> tuple[Any, dict[str, Any], dict[str, Any], dict[str, Any]]:
    import torch

    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
    if "model_state_dict" not in checkpoint:
        raise ValueError(f"Checkpoint {checkpoint_path} has no model_state_dict")

    config = dict(checkpoint.get("config") or fallback_config)
    labels = dict(checkpoint.get("labels") or fallback_labels)
    classes = labels.get("classes")
    if not isinstance(classes, list) or not classes:
        raise ValueError("Checkpoint labels must contain a non-empty classes array")

    model = build_model(len(classes), pretrained=False)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()
    return model, config, labels, checkpoint


def export_model(
    model: Any,
    output_path: Path,
    image_size: int,
    opset: int,
) -> float:
    import torch

    output_path.parent.mkdir(parents=True, exist_ok=True)
    dummy_input = torch.randn(1, 3, image_size, image_size, dtype=torch.float32)
    start = time.perf_counter()
    with torch.no_grad():
        torch.onnx.export(
            model,
            dummy_input,
            str(output_path),
            export_params=True,
            opset_version=opset,
            do_constant_folding=True,
            input_names=["image"],
            output_names=["logits"],
            dynamic_axes=None,
            dynamo=False,
        )
    return time.perf_counter() - start


def validate_onnx_model(path: Path) -> dict[str, Any]:
    import onnx

    model = onnx.load(str(path))
    onnx.checker.check_model(model)
    graph_inputs = [value.name for value in model.graph.input]
    graph_outputs = [value.name for value in model.graph.output]
    return {
        "ir_version": int(model.ir_version),
        "opset_imports": [
            {"domain": item.domain or "ai.onnx", "version": int(item.version)}
            for item in model.opset_import
        ],
        "inputs": graph_inputs,
        "outputs": graph_outputs,
    }


def load_verification_images(
    dataset_path: Path,
    image_size: int,
    sample_count: int,
    seed: int,
) -> tuple[np.ndarray, list[int], str]:
    from datasets import load_from_disk

    dataset_dict = load_from_disk(str(dataset_path))
    split_name = "test" if "test" in dataset_dict else "validation"
    if split_name not in dataset_dict:
        raise RuntimeError("Prepared dataset must contain a test or validation split")

    split = dataset_dict[split_name]
    if len(split) == 0:
        raise RuntimeError(f"Prepared dataset split '{split_name}' is empty")

    image_column = find_image_column(split)
    _, transform = build_transforms(image_size)
    torch_dataset = TorchImageDataset(split, image_column, transform)

    rng = np.random.default_rng(seed)
    count = min(sample_count, len(torch_dataset))
    selected_indices = rng.choice(len(torch_dataset), size=count, replace=False)

    images: list[np.ndarray] = []
    labels: list[int] = []
    for index in selected_indices.tolist():
        tensor, label = torch_dataset[int(index)]
        images.append(tensor.numpy().astype(np.float32, copy=False))
        labels.append(int(label))

    return np.stack(images, axis=0), labels, split_name


def compare_outputs(
    pytorch_logits: np.ndarray,
    onnx_logits: np.ndarray,
    atol: float,
    rtol: float,
) -> dict[str, Any]:
    if pytorch_logits.shape != onnx_logits.shape:
        raise ValueError(
            f"Output shape mismatch: PyTorch {pytorch_logits.shape}, ONNX {onnx_logits.shape}"
        )

    absolute = np.abs(pytorch_logits - onnx_logits)
    denominator = np.maximum(np.abs(pytorch_logits), np.finfo(np.float32).eps)
    relative = absolute / denominator
    torch_predictions = np.argmax(pytorch_logits, axis=1)
    onnx_predictions = np.argmax(onnx_logits, axis=1)
    prediction_matches = torch_predictions == onnx_predictions
    allclose = bool(np.allclose(pytorch_logits, onnx_logits, atol=atol, rtol=rtol))

    return {
        "samples": int(pytorch_logits.shape[0]),
        "output_shape": list(pytorch_logits.shape),
        "max_absolute_difference": float(absolute.max(initial=0.0)),
        "mean_absolute_difference": float(absolute.mean()),
        "max_relative_difference": float(relative.max(initial=0.0)),
        "predicted_class_matches": int(prediction_matches.sum()),
        "predicted_class_match_rate": float(prediction_matches.mean()),
        "all_outputs_close": allclose,
        "absolute_tolerance": float(atol),
        "relative_tolerance": float(rtol),
    }


def verify_runtime_parity(
    model: Any,
    onnx_path: Path,
    images: np.ndarray,
    atol: float,
    rtol: float,
) -> tuple[dict[str, Any], np.ndarray, np.ndarray]:
    import onnxruntime as ort
    import torch

    pytorch_batches: list[np.ndarray] = []
    pytorch_start = time.perf_counter()
    with torch.no_grad():
        for image in images:
            logits = model(torch.from_numpy(image[None, ...]))
            pytorch_batches.append(logits.numpy())
    pytorch_seconds = time.perf_counter() - pytorch_start
    pytorch_logits = np.concatenate(pytorch_batches, axis=0)

    session = ort.InferenceSession(
        str(onnx_path),
        providers=["CPUExecutionProvider"],
    )
    input_name = session.get_inputs()[0].name
    output_name = session.get_outputs()[0].name

    onnx_batches: list[np.ndarray] = []
    onnx_start = time.perf_counter()
    for image in images:
        output = session.run([output_name], {input_name: image[None, ...]})[0]
        onnx_batches.append(np.asarray(output, dtype=np.float32))
    onnx_seconds = time.perf_counter() - onnx_start
    onnx_logits = np.concatenate(onnx_batches, axis=0)

    comparison = compare_outputs(pytorch_logits, onnx_logits, atol, rtol)
    comparison.update(
        {
            "pytorch_seconds": float(pytorch_seconds),
            "onnxruntime_seconds": float(onnx_seconds),
            "pytorch_ms_per_image": float(pytorch_seconds * 1000 / len(images)),
            "onnxruntime_ms_per_image": float(onnx_seconds * 1000 / len(images)),
            "onnxruntime_providers": session.get_providers(),
            "input_name": input_name,
            "output_name": output_name,
        }
    )
    return comparison, pytorch_logits, onnx_logits


def softmax(values: np.ndarray) -> np.ndarray:
    shifted = values - np.max(values, axis=1, keepdims=True)
    exponentials = np.exp(shifted)
    return exponentials / exponentials.sum(axis=1, keepdims=True)


def save_sample_comparisons(
    path: Path,
    labels: list[int],
    classes: list[str],
    pytorch_logits: np.ndarray,
    onnx_logits: np.ndarray,
) -> None:
    pytorch_probabilities = softmax(pytorch_logits)
    onnx_probabilities = softmax(onnx_logits)
    rows: list[dict[str, Any]] = []
    for index, true_id in enumerate(labels):
        torch_id = int(np.argmax(pytorch_probabilities[index]))
        onnx_id = int(np.argmax(onnx_probabilities[index]))
        rows.append(
            {
                "sample_index": index,
                "true_id": true_id,
                "true_label": classes[true_id],
                "pytorch_id": torch_id,
                "pytorch_label": classes[torch_id],
                "pytorch_confidence": float(pytorch_probabilities[index, torch_id]),
                "onnx_id": onnx_id,
                "onnx_label": classes[onnx_id],
                "onnx_confidence": float(onnx_probabilities[index, onnx_id]),
                "predictions_match": torch_id == onnx_id,
                "max_logit_difference": float(
                    np.max(np.abs(pytorch_logits[index] - onnx_logits[index]))
                ),
            }
        )
    path.write_text(json.dumps(rows, indent=2), encoding="utf-8")


def main() -> None:
    args = parse_args()
    fallback_config = load_json(args.config_file)
    validate_inputs(fallback_config, args.checkpoint, args.verification_samples, args.opset)
    fallback_labels = load_json(Path(fallback_config["labels_path"]))
    prepare_output_dir(args.output_dir, args.overwrite)

    model, config, labels, checkpoint = load_checkpoint_model(
        args.checkpoint,
        fallback_config,
        fallback_labels,
    )
    classes = labels["classes"]
    image_size = int(config["image_size"])
    dataset_path = Path(config.get("dataset_path", fallback_config["dataset_path"]))
    if not dataset_path.exists():
        raise FileNotFoundError(f"Prepared dataset not found: {dataset_path}")

    set_seed(int(config.get("random_seed", 42)))
    model_path = args.model_output or args.output_dir / "plant_disease_fp32.onnx"
    if not model_path.is_absolute() and model_path.parent == Path("."):
        model_path = args.output_dir / model_path

    print(
        f"Exporting MobileNetV3-Small with {len(classes)} classes and fixed input "
        f"shape [1, 3, {image_size}, {image_size}]"
    )
    export_seconds = export_model(model, model_path, image_size, args.opset)
    onnx_metadata = validate_onnx_model(model_path)

    images, true_labels, verification_split = load_verification_images(
        dataset_path,
        image_size,
        args.verification_samples,
        int(config.get("random_seed", 42)),
    )
    parity, pytorch_logits, onnx_logits = verify_runtime_parity(
        model,
        model_path,
        images,
        args.atol,
        args.rtol,
    )

    file_size_bytes = model_path.stat().st_size
    report = {
        "model_path": str(model_path),
        "checkpoint": str(args.checkpoint),
        "classes": classes,
        "num_classes": len(classes),
        "input_shape": [1, 3, image_size, image_size],
        "output_shape": [1, len(classes)],
        "opset": args.opset,
        "export_seconds": float(export_seconds),
        "file_size_bytes": int(file_size_bytes),
        "file_size_megabytes": float(file_size_bytes / (1024**2)),
        "verification_split": verification_split,
        "verification": parity,
        "onnx": onnx_metadata,
        "best_validation_macro_f1": checkpoint.get("best_macro_f1"),
    }
    (args.output_dir / "export_report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    (args.output_dir / "labels.json").write_text(
        json.dumps(labels, indent=2), encoding="utf-8"
    )
    save_sample_comparisons(
        args.output_dir / "verification_samples.json",
        true_labels,
        classes,
        pytorch_logits,
        onnx_logits,
    )

    if not parity["all_outputs_close"] or parity["predicted_class_match_rate"] < 1.0:
        raise RuntimeError(
            "ONNX export completed, but parity verification failed. "
            f"See {args.output_dir / 'export_report.json'}"
        )

    print(
        f"ONNX validation passed. {parity['predicted_class_matches']}/{parity['samples']} "
        "verification predictions matched PyTorch."
    )
    print(
        f"Maximum absolute logit difference: {parity['max_absolute_difference']:.8f} | "
        f"model size: {report['file_size_megabytes']:.2f} MB"
    )
    print(f"Export artifacts saved to: {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
