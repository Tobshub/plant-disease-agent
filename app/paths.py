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


def model_path() -> Path:
    return bundle_root() / "models" / "plant_disease_fp32.onnx"


def labels_path() -> Path:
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
