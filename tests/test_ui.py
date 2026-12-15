from app.image_quality import ImageQualityResult
from app.main import (
    _format_footer,
    _format_guidance,
    _format_predictions,
    _format_quality_rejection,
    _format_result_card,
    _format_supported_crops,
    build_app,
    clear_outputs,
    launch_settings,
    offline_theme,
)
from app.paths import labels_path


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
            {
                "label": "tomato___late_blight",
                "plant": "Tomato",
                "condition": "Late Blight",
                "confidence": 0.92,
            },
            {
                "label": "pepper___bacterial_spot",
                "plant": "Pepper",
                "condition": "Bacterial Spot",
                "confidence": 0.07,
            },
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
    assert (
        "Test summary" in output and "Action one" in output and "High concern" in output
    )


def test_ambiguous_guidance_shows_banner_but_keeps_guidance() -> None:
    output = _format_guidance(sample_result(status="ambiguous"))
    assert "Multiple conditions are plausible" in output
    assert "Test summary" in output
    assert "Possible next steps" in output
    assert "not confirmed" in output


def test_uncertain_card_is_not_a_diagnosis() -> None:
    output = _format_result_card(sample_result(status="uncertain"))
    assert 'data-status="uncertain"' in output
    assert "Not a diagnosis" in output
    assert "too low" in output
    assert "Late Blight" not in output
    assert "Tomato" not in output


def test_ambiguous_card_recommends_another_photo() -> None:
    output = _format_result_card(sample_result(status="ambiguous"))
    assert 'data-status="ambiguous"' in output
    assert "More than one condition is plausible" in output
    assert "another photo" in output


def test_supported_crops_are_derived_from_labels() -> None:
    output = _format_supported_crops(str(labels_path()))
    assert "Cassava" in output
    assert "Northern Leaf Blight" in output
    assert "Bacterial Spot" in output
    assert "Late Blight" in output
    assert "Potato" in output
    assert "Leaf Mold" in output
    assert "not supported" in output


def test_clear_outputs_resets_results_and_feedback() -> None:
    cleared = clear_outputs()
    image, result, predictions, guidance, state = cleared[:5]
    confirmation = cleared[11]
    visibility_updates = cleared[5:11]
    assert image is None
    assert result == predictions == guidance == confirmation == ""
    assert state is None
    assert all(update.get("visible") is False for update in visibility_updates)


def test_event_outputs_are_gradio_components() -> None:
    from gradio import components

    demo = build_app()
    for block_fn in demo.fns.values():
        for block in list(block_fn.inputs) + list(block_fn.outputs):
            assert isinstance(block, components.Component)


def test_config_uses_builtin_components_without_remote_examples() -> None:
    demo = build_app()
    config = str(demo.config)
    assert "offlineimage" not in config
    assert "offlinefile" not in config
    assert "raw.githubusercontent.com" not in config
    assert "sample_file.pdf" not in config


def test_footer_includes_app_and_model_version() -> None:
    footer = _format_footer()
    assert "Plant Disease Agent" in footer
    assert "0.1.0" in footer
    assert "leafwise-24-fp32-v2" in footer


def test_launch_stays_on_loopback_without_sharing() -> None:
    settings = launch_settings(port=7860, open_browser=False)
    assert settings["server_name"] == "127.0.0.1"
    assert settings["share"] is False
    assert settings["server_port"] == 7860


def test_theme_does_not_reference_remote_fonts() -> None:
    theme = offline_theme()
    assert theme._stylesheets == []


def test_blocks_disable_analytics() -> None:
    demo = build_app()
    assert demo.analytics_enabled is False


def test_uncertain_guidance_does_not_present_diagnosis() -> None:
    output = _format_guidance(sample_result(status="uncertain"))
    assert "Test summary" not in output
    assert "Retake the photo" in output
    assert "not</strong> shown as a diagnosis" in output


def test_quality_rejection_lists_reasons_and_retake_tips() -> None:
    quality = ImageQualityResult(
        accepted=False, reasons=["Image appears too blurry."], metrics={}
    )
    output = _format_quality_rejection(quality)
    assert "Image appears too blurry." in output
    assert "steady" in output.lower()
