from __future__ import annotations

import json

import pytest

from app.inference import PlantDiseaseClassifier
from app.knowledge_base import KnowledgeBase

MODEL_PATH = "models/plant_disease_fp32.onnx"
LABELS_PATH = "models/labels.json"
KB_PATH = "data/disease_info.json"


def test_missing_model_file_raises_clear_error(tmp_path) -> None:
    with pytest.raises(FileNotFoundError, match="ONNX model not found"):
        PlantDiseaseClassifier(tmp_path / "missing.onnx", LABELS_PATH)


def test_missing_labels_file_raises_clear_error(tmp_path) -> None:
    with pytest.raises(FileNotFoundError, match="Labels file not found"):
        PlantDiseaseClassifier(MODEL_PATH, tmp_path / "missing.json")


def test_malformed_labels_json_raises_clear_error(tmp_path) -> None:
    bad_labels = tmp_path / "labels.json"
    bad_labels.write_text(json.dumps({"classes": []}), encoding="utf-8")
    with pytest.raises(ValueError, match="non-empty 'classes'"):
        PlantDiseaseClassifier(MODEL_PATH, bad_labels)


def test_missing_knowledge_base_file_raises_clear_error(tmp_path) -> None:
    with pytest.raises(FileNotFoundError, match="Knowledge-base file not found"):
        KnowledgeBase(tmp_path / "missing.json")


def test_malformed_knowledge_base_entry_raises_clear_error(tmp_path) -> None:
    kb_path = tmp_path / "kb.json"
    kb_path.write_text(json.dumps({"tomato___late_blight": {"plant": "Tomato"}}), encoding="utf-8")
    with pytest.raises(ValueError, match="missing"):
        KnowledgeBase(kb_path)


def test_missing_knowledge_base_entry_returns_fallback() -> None:
    kb = KnowledgeBase(KB_PATH)
    entry = kb.get("not_a_real_label")
    assert entry["condition"] == "Unsupported result"
    assert entry["label"] == "not_a_real_label"


def test_corrupt_image_raises_value_error() -> None:
    classifier = PlantDiseaseClassifier(MODEL_PATH, LABELS_PATH)
    with pytest.raises(ValueError, match="not a readable image"):
        classifier.predict(b"not an image")


def test_output_shape_mismatch_at_init_raises_clear_error(tmp_path) -> None:
    labels_path = tmp_path / "labels.json"
    labels_path.write_text(
        json.dumps({"classes": [f"class_{i}" for i in range(20)]}), encoding="utf-8"
    )
    with pytest.raises(ValueError, match="outputs"):
        PlantDiseaseClassifier(MODEL_PATH, labels_path)
