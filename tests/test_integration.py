from __future__ import annotations

import numpy as np
import pytest
from PIL import Image

import app.main as app_main
from app.inference import PlantDiseaseClassifier, Thresholds
from app.knowledge_base import KnowledgeBase
from app.paths import (
    labels_path,
    model_path,
    reference_labels_path,
    reference_model_path,
)
from app.preprocessing import load_image

MODEL_PATH = str(model_path())
LABELS_PATH = str(labels_path())
KB_PATH = "data/disease_info.json"

COMMON_KWARGS = {
    "model_path": MODEL_PATH,
    "labels_path": LABELS_PATH,
    "knowledge_base_path": KB_PATH,
    "threads": None,
    "logging_enabled": False,
}


def _clear_image() -> Image.Image:
    rng = np.random.default_rng(42)
    noise = rng.integers(80, 180, size=(300, 300, 3), dtype=np.uint8)
    return Image.fromarray(noise)


def _blurry_image() -> Image.Image:
    gradient = np.tile(np.linspace(60, 200, 300).astype(np.uint8), (300, 1))
    return Image.fromarray(np.stack([gradient] * 3, axis=-1))


def _dark_image() -> Image.Image:
    return Image.new("RGB", (300, 300), (5, 5, 5))


def setup_function() -> None:
    app_main.load_runtime.cache_clear()


def test_valid_image_yields_accepted_response() -> None:
    result_html, predictions_html, _guidance_html, feedback_state, show_feedback = (
        app_main.analyze_image(
            _clear_image(),
            minimum_confidence=0.65,
            minimum_margin=0.15,
            **COMMON_KWARGS,
        )
    )
    assert feedback_state is not None
    assert feedback_state["status"] == "accepted"
    assert show_feedback is True
    assert "Result accepted" in result_html
    assert "Top predictions" in predictions_html


def test_high_confidence_threshold_forces_uncertain() -> None:
    result_html, _predictions_html, guidance_html, feedback_state, show_feedback = (
        app_main.analyze_image(
            _clear_image(),
            minimum_confidence=0.999,
            minimum_margin=0.15,
            **COMMON_KWARGS,
        )
    )
    assert feedback_state is None
    assert show_feedback is False
    assert "Unable to identify reliably" in result_html
    assert "Retake the photo" in guidance_html


def test_high_margin_threshold_forces_ambiguous() -> None:
    result_html, _predictions_html, guidance_html, feedback_state, show_feedback = (
        app_main.analyze_image(
            _clear_image(),
            minimum_confidence=0.5,
            minimum_margin=0.999,
            **COMMON_KWARGS,
        )
    )
    assert feedback_state is not None
    assert feedback_state["status"] == "ambiguous"
    assert show_feedback is True
    assert "Similar possibilities detected" in result_html
    assert "Multiple conditions are plausible" in guidance_html


def test_blurry_image_rejected_before_inference(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[object] = []
    monkeypatch.setattr(
        PlantDiseaseClassifier, "predict", lambda self, *a, **k: calls.append(1)
    )

    result_html, predictions_html, _guidance_html, feedback_state, show_feedback = (
        app_main.analyze_image(
            _blurry_image(),
            minimum_confidence=0.65,
            minimum_margin=0.15,
            **COMMON_KWARGS,
        )
    )

    assert calls == []
    assert feedback_state is None
    assert show_feedback is False
    assert "Image quality too low" in result_html
    assert predictions_html == ""


def test_dark_image_rejected_before_inference(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[object] = []
    monkeypatch.setattr(
        PlantDiseaseClassifier, "predict", lambda self, *a, **k: calls.append(1)
    )

    result_html, *_rest = app_main.analyze_image(
        _dark_image(), minimum_confidence=0.65, minimum_margin=0.15, **COMMON_KWARGS
    )

    assert calls == []
    assert "Image quality too low" in result_html


def test_missing_kb_entry_returns_safe_fallback() -> None:
    kb = KnowledgeBase(KB_PATH)
    fallback = kb.get("not_a_real_label")
    assert fallback["condition"] == "Unsupported result"
    assert fallback["recommended_actions"]


def test_all_model_labels_have_kb_entries() -> None:
    classifier = PlantDiseaseClassifier(MODEL_PATH, LABELS_PATH)
    kb = KnowledgeBase(KB_PATH, expected_labels=classifier.classes)
    assert len(kb) == len(classifier.classes)


def test_top_three_sorted_descending_and_confidences_sum_to_one() -> None:
    classifier = PlantDiseaseClassifier(
        MODEL_PATH, LABELS_PATH, thresholds=Thresholds()
    )
    result = classifier.predict(_clear_image(), top_k=len(classifier.classes))
    confidences = [p["confidence"] for p in result["predictions"]]
    assert confidences == sorted(confidences, reverse=True)
    assert sum(confidences) == pytest.approx(1.0, abs=1e-3)


def test_synthetic_split_image_is_uncertain_on_the_reference_model() -> None:
    classifier = PlantDiseaseClassifier(
        reference_model_path(), reference_labels_path(), thresholds=Thresholds()
    )
    result = classifier.predict(load_image("data/test_images/uncertain_split.png"))
    assert result["status"] == "uncertain"
    assert result["confidence"] < 0.65


@pytest.mark.xfail(
    strict=True,
    reason=(
        "Known limitation: the 24-class model accepts this synthetic two-colour frame "
        "as potato___healthy at about 92%. Thresholds cannot fix this without hurting "
        "real leaves; see models/leafwise-24/README.md."
    ),
)
def test_synthetic_split_image_is_uncertain_on_the_committed_model() -> None:
    classifier = PlantDiseaseClassifier(
        MODEL_PATH, LABELS_PATH, thresholds=Thresholds()
    )
    result = classifier.predict(load_image("data/test_images/uncertain_split.png"))
    assert result["status"] == "uncertain"
    assert result["confidence"] < 0.65


def test_model_is_loaded_once_across_repeated_calls() -> None:
    first = app_main.load_runtime(MODEL_PATH, LABELS_PATH, KB_PATH, 0.65, 0.15, None)
    second = app_main.load_runtime(MODEL_PATH, LABELS_PATH, KB_PATH, 0.65, 0.15, None)
    assert first is second


def test_repeated_predictions_reuse_the_same_session() -> None:
    classifier = PlantDiseaseClassifier(
        MODEL_PATH, LABELS_PATH, thresholds=Thresholds()
    )
    session = classifier.session
    image = _clear_image()
    for _ in range(12):
        result = classifier.predict(image)
        assert result["predictions"]
        assert result["status"] in {"accepted", "ambiguous", "uncertain"}
    assert classifier.session is session


def test_corrupt_bytes_do_not_reach_the_model(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[object] = []
    monkeypatch.setattr(
        PlantDiseaseClassifier, "predict", lambda *_args, **_kwargs: calls.append(1)
    )
    with pytest.raises(app_main.gr.Error, match="not a readable image"):
        app_main.analyze_image(
            b"not an image",
            minimum_confidence=0.65,
            minimum_margin=0.15,
            **COMMON_KWARGS,
        )
    assert calls == []
