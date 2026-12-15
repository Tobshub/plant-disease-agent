from __future__ import annotations

import sys
from pathlib import Path


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def bundle_root() -> Path:
    """Directory that contains read-only models, labels, and the knowledge base.

    A normal checkout uses the repository root. A PyInstaller build reads the
    files bundled next to the executable (``sys._MEIPASS``).
    """
    if is_frozen():
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            return Path(meipass)
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def writable_root() -> Path:
    """Directory for logs and other files the app creates at runtime."""
    if is_frozen():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


# The app runs the 24-class model in models/leafwise-24/. The original 13-class
# model and labels stay in models/ unchanged as the reference they were checked
# against; nothing in the app overwrites them.
MODEL_DIR_NAME = "leafwise-24"


def model_dir() -> Path:
    return bundle_root() / "models" / MODEL_DIR_NAME


def model_path() -> Path:
    return model_dir() / "plant_disease_fp32.onnx"


def labels_path() -> Path:
    return model_dir() / "labels.json"


def reference_model_path() -> Path:
    """The original 13-class FP32 model, kept unchanged for comparison."""
    return bundle_root() / "models" / "plant_disease_fp32.onnx"


def reference_labels_path() -> Path:
    """Labels for the original 13-class model, kept unchanged for comparison."""
    return bundle_root() / "models" / "labels.json"


def knowledge_base_path() -> Path:
    return bundle_root() / "data" / "disease_info.json"


def runtime_dir() -> Path:
    return writable_root() / "data" / "runtime"


def feedback_path() -> Path:
    return runtime_dir() / "feedback.jsonl"


def feedback_csv_path() -> Path:
    return runtime_dir() / "feedback.csv"


def predictions_path() -> Path:
    return runtime_dir() / "predictions.jsonl"


def test_images_dir() -> Path:
    return bundle_root() / "data" / "test_images"


def artifacts_dir() -> Path:
    return writable_root() / "artifacts"


def benchmark_report_path() -> Path:
    return artifacts_dir() / "local_benchmark.json"
