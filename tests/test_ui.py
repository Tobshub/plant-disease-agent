from app.image_quality import ImageQualityResult
from app.main import (
    _format_guidance,
    _format_predictions,
    _format_quality_rejection,
    _format_result_card,
)


def sample_result(status: str = "accepted") -> dict:
    return {
        "status": status,
        "plant": "Tomato",
        "condition": "Late Blight",
        "confidence": 0.92,
        "top_two_margin": 0.81,
        "inference_ms": 5.2,
        "model": "plant_disease_fp32.onnx",
        "predictions": [
            {"label": "tomato___late_blight", "plant": "Tomato", "condition": "Late Blight", "confidence": 0.92},
            {"label": "pepper___bacterial_spot", "plant": "Pepper", "condition": "Bacterial Spot", "confidence": 0.07},
        ],
        "guidance": {
            "summary": "Test summary",
            "common_signs": ["Sign one"],
            "recommended_actions": ["Action one"],
            "photo_advice": ["Photo one"],
            "severity": "high",
            "disclaimer": "Test disclaimer",
        },
    }


def test_result_card_contains_main_prediction() -> None:
    output = _format_result_card(sample_result())
    assert "Tomato" in output and "Late Blight" in output and "92.0%" in output


def test_predictions_include_ranked_results() -> None:
    output = _format_predictions(sample_result()["predictions"])
    assert "1. Tomato" in output and "2. Pepper" in output


def test_guidance_uses_top_label() -> None:
    output = _format_guidance(sample_result())
    assert "Test summary" in output and "Action one" in output and "High concern" in output


def test_ambiguous_guidance_shows_banner_but_keeps_guidance() -> None:
    output = _format_guidance(sample_result(status="ambiguous"))
    assert "Multiple conditions are plausible" in output
    assert "Test summary" in output


def test_uncertain_guidance_does_not_present_diagnosis() -> None:
    output = _format_guidance(sample_result(status="uncertain"))
    assert "Test summary" not in output
    assert "Retake the photo" in output
    assert "not</strong> shown as a diagnosis" in output


def test_quality_rejection_lists_reasons_and_retake_tips() -> None:
    quality = ImageQualityResult(accepted=False, reasons=["Image appears too blurry."], metrics={})
    output = _format_quality_rejection(quality)
    assert "Image appears too blurry." in output
    assert "steady" in output.lower()
