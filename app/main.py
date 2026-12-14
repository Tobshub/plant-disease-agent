from __future__ import annotations

import argparse
import html
import sys
from functools import lru_cache
from pathlib import Path
from typing import Any

import gradio as gr
from PIL import Image

from app.feedback import record_feedback
from app.image_quality import ImageQualityResult, assess_image_quality
from app.inference import PlantDiseaseClassifier, Thresholds
from app.labels_display import group_labels_by_plant, load_supported_classes
from app.logging_utils import log_prediction
from app.version import APP_NAME, APP_VERSION, MODEL_VERSION

DEFAULT_MODEL = Path("models/plant_disease_fp32.onnx")
DEFAULT_LABELS = Path("models/labels.json")
DEFAULT_KNOWLEDGE_BASE = Path("data/disease_info.json")

STATUS_LABELS = {
    "accepted": "Result accepted",
    "ambiguous": "Similar possibilities detected",
    "uncertain": "Unable to identify reliably",
    "quality_rejected": "Image quality too low",
}
STATUS_ICONS = {"accepted": "✓", "ambiguous": "!", "uncertain": "?", "quality_rejected": "⚠"}
SEVERITY_LABELS = {
    "none": "No disease detected",
    "low": "Low concern",
    "moderate": "Moderate concern",
    "high": "High concern",
}

RETAKE_TIPS = [
    "Use natural daylight and avoid heavy shadows or glare.",
    "Fill most of the frame with a single leaf, in focus.",
    "Hold the camera steady and get close enough to see detail.",
]

APP_CSS = """
.gradio-container { max-width: 1180px !important; margin: 0 auto !important; }
.hero { padding: 1.25rem 0 0.25rem; }
.hero h1 { margin-bottom: 0.25rem; font-size: clamp(1.4rem, 5vw, 2rem); }
.offline-note { border: 1px solid var(--border-color-primary); border-radius: 12px; padding: 0.8rem 1rem; margin: 0.5rem 0 1rem; }
.result-card { border: 1px solid var(--border-color-primary); border-radius: 14px; padding: 1rem 1.1rem; margin-bottom: 0.75rem; }
.result-card h2 { margin: 0.2rem 0 0.35rem; }
.result-card p { margin: 0.25rem 0; }
.status-accepted { border-left: 5px solid #2f855a; }
.status-ambiguous { border-left: 5px solid #b7791f; }
.status-uncertain { border-left: 5px solid #c53030; }
.status-quality_rejected { border-left: 5px solid #718096; }
.ambiguous-banner { background: rgba(183, 121, 31, 0.12); border-radius: 10px; padding: 0.6rem 0.8rem; margin-bottom: 0.6rem; }
.prediction-row { display: grid; grid-template-columns: 1fr auto; gap: 0.75rem; padding: 0.5rem 0; border-bottom: 1px solid var(--border-color-primary); }
.prediction-row:last-child { border-bottom: 0; }
.small-muted { opacity: 0.76; font-size: 0.92rem; }
.app-footer { opacity: 0.65; font-size: 0.85rem; text-align: center; margin-top: 1rem; }
@media (max-width: 640px) {
  .gradio-container { padding: 0 0.5rem; }
}
"""


@lru_cache(maxsize=1)
def load_runtime(
    model_path: str,
    labels_path: str,
    knowledge_base_path: str,
    minimum_confidence: float,
    minimum_margin: float,
    threads: int | None,
) -> PlantDiseaseClassifier:
    return PlantDiseaseClassifier(
        model_path,
        labels_path,
        thresholds=Thresholds(minimum_confidence, minimum_margin),
        intra_op_threads=threads,
        knowledge_base_path=knowledge_base_path,
    )


def _escape(value: Any) -> str:
    return html.escape(str(value))


def _format_list(items: list[str] | None) -> str:
    if not items:
        return "<p>Not available.</p>"
    return "<ul>" + "".join(f"<li>{_escape(item)}</li>" for item in items) + "</ul>"


def _format_retake_tips() -> str:
    return _format_list(RETAKE_TIPS)


def _format_quality_rejection(quality: ImageQualityResult) -> str:
    reasons = _format_list(quality.reasons)
    return f"""
    <div class="result-card status-quality_rejected">
      <div class="small-muted">{STATUS_ICONS['quality_rejected']} {_escape(STATUS_LABELS['quality_rejected'])}</div>
      <h2>We couldn't analyze this photo</h2>
      <p>The image did not pass basic quality checks, so it was rejected before running the model.</p>
      <p><strong>Why:</strong></p>
      {reasons}
      <p><strong>How to fix it:</strong></p>
      {_format_retake_tips()}
    </div>
    """


def _format_result_card(result: dict[str, Any]) -> str:
    status = result["status"]
    confidence = float(result["confidence"]) * 100
    margin = float(result["top_two_margin"]) * 100
    if status == "accepted":
        message = "The top prediction passed the configured confidence checks."
    elif status == "ambiguous":
        message = "The top predictions are close together. Review the alternatives and consider taking another photo."
    else:
        message = "The model is not confident enough to identify this image reliably. This is not a diagnosis."
    return f"""
    <div class="result-card status-{_escape(status)}">
      <div class="small-muted">{STATUS_ICONS.get(status, '•')} {_escape(STATUS_LABELS.get(status, status.title()))}</div>
      <h2>{_escape(result['plant'])} — {_escape(result['condition'])}</h2>
      <p><strong>Confidence:</strong> {confidence:.1f}%</p>
      <p><strong>Top-two margin:</strong> {margin:.1f}%</p>
      <p>{_escape(message)}</p>
      <p class="small-muted">Inference: {float(result['inference_ms']):.1f} ms · {_escape(result['model'])}</p>
    </div>
    """


def _format_predictions(predictions: list[dict[str, Any]], *, note: str | None = None) -> str:
    rows = []
    for index, prediction in enumerate(predictions, start=1):
        rows.append(
            f'<div class="prediction-row"><div><strong>{index}. {_escape(prediction["plant"])} — {_escape(prediction["condition"])}</strong></div><div>{float(prediction["confidence"]) * 100:.1f}%</div></div>'
        )
    heading = "Top predictions" + (f" <span class='small-muted'>({_escape(note)})</span>" if note else "")
    return f'<div class="result-card"><h3>{heading}</h3>' + "".join(rows) + "</div>"


def _format_guidance(result: dict[str, Any]) -> str:
    status = result["status"]

    if status == "uncertain":
        return f"""
        <div class="result-card status-uncertain">
          <h3>Retake the photo</h3>
          <p>The top class is <strong>not</strong> shown as a diagnosis because confidence was too low.</p>
          {_format_retake_tips()}
        </div>
        """

    entry = result.get("guidance")
    if not entry:
        return '<div class="result-card"><h3>Guidance unavailable</h3><p>No local knowledge-base entry was found for this prediction.</p></div>'

    severity = SEVERITY_LABELS.get(str(entry.get("severity", "")).lower(), str(entry.get("severity", "Not specified")).title())
    banner = ""
    if status == "ambiguous":
        banner = '<div class="ambiguous-banner"><strong>Multiple conditions are plausible.</strong> Treat this guidance as a starting point, not a confirmed diagnosis, and consider taking another photo.</div>'

    return f"""
    {banner}
    <div class="result-card"><h3>About this result</h3><p><strong>Severity:</strong> {_escape(severity)}</p><p>{_escape(entry.get('summary', 'No summary available.'))}</p></div>
    <div class="result-card"><h3>Common signs</h3>{_format_list(entry.get('common_signs'))}</div>
    <div class="result-card"><h3>Recommended next steps</h3>{_format_list(entry.get('recommended_actions'))}</div>
    <div class="result-card"><h3>Photo advice</h3>{_format_list(entry.get('photo_advice'))}</div>
    <div class="result-card"><h3>Important limitation</h3><p>{_escape(entry.get('disclaimer', 'Image-based identification may be incorrect.'))}</p></div>
    """


def _format_supported_crops(labels_path: str) -> str:
    grouped = group_labels_by_plant(load_supported_classes(labels_path))
    items = "".join(
        f"<li><strong>{_escape(plant)}:</strong> {_escape(', '.join(conditions))}</li>"
        for plant, conditions in grouped.items()
    )
    return (
        f"<ul>{items}</ul>"
        "<p class='small-muted'>Other crops and conditions are outside this prototype's scope and may "
        "produce unreliable results.</p>"
    )


def analyze_image(
    image: Image.Image | None,
    *,
    model_path: str,
    labels_path: str,
    knowledge_base_path: str,
    minimum_confidence: float,
    minimum_margin: float,
    threads: int | None,
    logging_enabled: bool,
) -> tuple[str, str, str, dict[str, Any] | None, bool]:
    if image is None:
        raise gr.Error("Upload or capture a leaf image before analyzing.")

    quality = assess_image_quality(image)
    if not quality.accepted:
        log_prediction(
            {"status": "quality_rejected", "predictions": [], "confidence": None, "inference_ms": None},
            quality_metrics=quality.metrics,
            enabled=logging_enabled,
        )
        return _format_quality_rejection(quality), "", "", None, False

    try:
        classifier = load_runtime(model_path, labels_path, knowledge_base_path, minimum_confidence, minimum_margin, threads)
        result = classifier.predict(image, top_k=3)
    except (FileNotFoundError, ValueError) as exc:
        raise gr.Error(str(exc)) from exc
    except RuntimeError as exc:
        raise gr.Error(f"Inference failed: {exc}") from exc
    except Exception as exc:
        raise gr.Error(f"Analysis failed: {exc}") from exc

    log_prediction(result, quality_metrics=quality.metrics, enabled=logging_enabled)

    note = "for reference only" if result["status"] == "uncertain" else None
    show_feedback = result["status"] in ("accepted", "ambiguous")
    feedback_state = result if show_feedback else None

    return (
        _format_result_card(result),
        _format_predictions(result["predictions"], note=note),
        _format_guidance(result),
        feedback_state,
        show_feedback,
    )


def clear_outputs() -> tuple[None, str, str, str, None, bool, str, bool, bool]:
    return None, "", "", "", None, False, "", False, False


def build_app(
    *,
    model_path: str | Path = DEFAULT_MODEL,
    labels_path: str | Path = DEFAULT_LABELS,
    knowledge_base_path: str | Path = DEFAULT_KNOWLEDGE_BASE,
    minimum_confidence: float = 0.65,
    minimum_margin: float = 0.15,
    threads: int | None = None,
    logging_enabled: bool = True,
) -> gr.Blocks:
    model_path, labels_path, knowledge_base_path = map(str, (model_path, labels_path, knowledge_base_path))
    classes = load_supported_classes(labels_path)

    def run(image: Image.Image | None):
        return analyze_image(
            image,
            model_path=model_path,
            labels_path=labels_path,
            knowledge_base_path=knowledge_base_path,
            minimum_confidence=minimum_confidence,
            minimum_margin=minimum_margin,
            threads=threads,
            logging_enabled=logging_enabled,
        )

    def on_correct(state: dict[str, Any] | None):
        if state is None:
            return "", gr.update(visible=False), gr.update(visible=False)
        record_feedback(state, "correct")
        return "Thanks — feedback saved locally.", gr.update(visible=False), gr.update(visible=False)

    def on_not_sure(state: dict[str, Any] | None):
        if state is None:
            return "", gr.update(visible=False), gr.update(visible=False)
        record_feedback(state, "not_sure")
        return "Thanks — feedback saved locally.", gr.update(visible=False), gr.update(visible=False)

    def on_incorrect(state: dict[str, Any] | None):
        if state is None:
            return gr.update(visible=False), gr.update(visible=False), ""
        return gr.update(visible=True), gr.update(visible=True), ""

    def on_submit_correction(state: dict[str, Any] | None, correct_label: str | None):
        if state is None:
            return "", gr.update(visible=False), gr.update(visible=False)
        record_feedback(state, "incorrect", correct_label=correct_label)
        return "Thanks — feedback saved locally.", gr.update(visible=False), gr.update(visible=False)

    with gr.Blocks(title=APP_NAME) as demo:
        gr.Markdown(f'<div class="hero"><h1>{APP_NAME}</h1><p>Offline plant-leaf identification for cassava, corn, pepper, and tomato.</p></div>')
        gr.Markdown('<div class="offline-note"><strong>Offline mode:</strong> Images are processed on this computer. The app does not upload them or call an external AI service.</div>')
        with gr.Row(equal_height=False):
            with gr.Column(scale=5):
                image_input = gr.Image(label="Leaf image", type="pil", sources=["upload", "webcam", "clipboard"], image_mode="RGB", height=430)
                with gr.Row():
                    analyze_button = gr.Button("Analyze leaf", variant="primary", scale=2)
                    clear_button = gr.Button("Clear", scale=1)
                gr.Markdown("**Photo tips:** Use natural light, keep one leaf in focus, include the affected area, and avoid heavy shadows or blur.")
                with gr.Accordion("Supported crops & conditions", open=False):
                    gr.HTML(_format_supported_crops(labels_path))
            with gr.Column(scale=6):
                result_output = gr.HTML()
                predictions_output = gr.HTML()

        guidance_output = gr.HTML()

        feedback_state = gr.State(value=None)
        with gr.Row(visible=False) as feedback_row:
            gr.Markdown("**Was this result useful?**")
            correct_button = gr.Button("Correct")
            incorrect_button = gr.Button("Incorrect")
            not_sure_button = gr.Button("Not sure")
        correct_label_dropdown = gr.Dropdown(choices=classes, label="What is the correct label?", visible=False)
        submit_correction_button = gr.Button("Submit correction", visible=False)
        feedback_confirmation = gr.Markdown("")

        gr.Markdown("---\nThis prototype supports only its listed plant-condition classes. A prediction is not a definitive diagnosis. Confirm serious, spreading, or high-impact cases with a qualified agricultural professional.")
        gr.Markdown(f'<div class="app-footer">{_escape(APP_NAME)} v{_escape(APP_VERSION)} · model {_escape(MODEL_VERSION)}</div>')

        analyze_button.click(
            run,
            [image_input],
            [result_output, predictions_output, guidance_output, feedback_state, feedback_row],
            api_name="analyze",
        )
        clear_button.click(
            clear_outputs,
            [],
            [
                image_input,
                result_output,
                predictions_output,
                guidance_output,
                feedback_state,
                feedback_row,
                feedback_confirmation,
                correct_label_dropdown,
                submit_correction_button,
            ],
        )
        correct_button.click(on_correct, [feedback_state], [feedback_confirmation, correct_label_dropdown, submit_correction_button])
        not_sure_button.click(on_not_sure, [feedback_state], [feedback_confirmation, correct_label_dropdown, submit_correction_button])
        incorrect_button.click(on_incorrect, [feedback_state], [correct_label_dropdown, submit_correction_button, feedback_confirmation])
        submit_correction_button.click(
            on_submit_correction,
            [feedback_state, correct_label_dropdown],
            [feedback_confirmation, correct_label_dropdown, submit_correction_button],
        )
    return demo


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Launch the offline Gradio interface.")
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    parser.add_argument("--labels", type=Path, default=DEFAULT_LABELS)
    parser.add_argument("--knowledge-base", type=Path, default=DEFAULT_KNOWLEDGE_BASE)
    parser.add_argument("--minimum-confidence", type=float, default=0.65)
    parser.add_argument("--minimum-margin", type=float, default=0.15)
    parser.add_argument("--threads", type=int, default=None)
    parser.add_argument("--port", type=int, default=7860)
    parser.add_argument("--open-browser", action="store_true")
    parser.add_argument("--no-logging", action="store_true", help="Disable local prediction logging.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    try:
        load_runtime(
            str(args.model),
            str(args.labels),
            str(args.knowledge_base),
            args.minimum_confidence,
            args.minimum_margin,
            args.threads,
        )
    except Exception as exc:
        print(f"Startup validation failed: {exc}", file=sys.stderr)
        sys.exit(1)

    demo = build_app(
        model_path=args.model,
        labels_path=args.labels,
        knowledge_base_path=args.knowledge_base,
        minimum_confidence=args.minimum_confidence,
        minimum_margin=args.minimum_margin,
        threads=args.threads,
        logging_enabled=not args.no_logging,
    )
    demo.launch(server_name="127.0.0.1", server_port=args.port, share=False, inbrowser=args.open_browser, show_error=True, theme=gr.themes.Soft(), css=APP_CSS)


if __name__ == "__main__":
    main()
