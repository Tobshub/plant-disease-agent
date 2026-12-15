from __future__ import annotations

import json

import pytest

from app.inference import PlantDiseaseClassifier
from app.knowledge_base import KnowledgeBase
from app.paths import labels_path, model_path

MODEL_PATH = str(model_path())
LABELS_PATH = str(labels_path())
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
    kb_path.write_text(
        json.dumps({"tomato___late_blight": {"plant": "Tomato"}}), encoding="utf-8"
    )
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


def test_malformed_labels_json_syntax_raises_clear_error(tmp_path) -> None:
    bad_labels = tmp_path / "labels.json"
    bad_labels.write_text("{", encoding="utf-8")
    with pytest.raises(ValueError):
        PlantDiseaseClassifier(MODEL_PATH, bad_labels)


def test_onnx_runtime_init_failure_raises_clear_error(tmp_path) -> None:
    bad_model = tmp_path / "broken.onnx"
    bad_model.write_bytes(b"this is not an onnx model")
    with pytest.raises(RuntimeError, match="Failed to initialize ONNX Runtime"):
        PlantDiseaseClassifier(bad_model, LABELS_PATH)


def test_inference_exception_is_wrapped(monkeypatch: pytest.MonkeyPatch) -> None:
    from PIL import Image

    classifier = PlantDiseaseClassifier(MODEL_PATH, LABELS_PATH)

    def explode(*_args, **_kwargs):
        raise RuntimeError("session boom")

    monkeypatch.setattr(classifier.session, "run", explode)
    with pytest.raises(RuntimeError, match="ONNX Runtime inference failed"):
        classifier.predict(Image.new("RGB", (80, 80), (20, 40, 60)))


def test_unexpected_output_shape_raises_clear_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import numpy as np
    from PIL import Image

    classifier = PlantDiseaseClassifier(MODEL_PATH, LABELS_PATH)
    monkeypatch.setattr(
        classifier.session,
        "run",
        lambda *_args, **_kwargs: [np.zeros((1, 3), dtype=np.float32)],
    )
    with pytest.raises(ValueError, match="Unexpected model output shape"):
        classifier.predict(Image.new("RGB", (80, 80), (20, 40, 60)))


def test_unsupported_image_type_raises_clear_error() -> None:
    classifier = PlantDiseaseClassifier(MODEL_PATH, LABELS_PATH)
    with pytest.raises(TypeError, match="Unsupported image input type"):
        classifier.predict(12345)


def test_thread_count_reaches_session_options() -> None:
    classifier = PlantDiseaseClassifier(MODEL_PATH, LABELS_PATH, intra_op_threads=2)
    assert classifier.intra_op_threads == 2
    assert classifier.session.get_session_options().intra_op_num_threads == 2


def test_output_shape_mismatch_at_init_raises_clear_error(tmp_path) -> None:
    labels_path = tmp_path / "labels.json"
    labels_path.write_text(
        json.dumps({"classes": [f"class_{i}" for i in range(20)]}), encoding="utf-8"
    )
    with pytest.raises(ValueError, match="outputs"):
        PlantDiseaseClassifier(MODEL_PATH, labels_path)
