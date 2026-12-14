from __future__ import annotations

import os

os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"

import argparse
import html
import sys
from functools import lru_cache
from pathlib import Path
from typing import Any

import gradio as gr
from PIL import Image

from app.feedback import export_feedback_csv, record_feedback
from app.image_quality import ImageQualityResult, screen_image
from app.inference import PlantDiseaseClassifier, Thresholds, quality_rejection_payload
from app.labels_display import group_labels_by_plant, load_supported_classes
from app.logging_utils import log_prediction
from app.paths import knowledge_base_path, labels_path, model_path
from app.version import APP_NAME, APP_VERSION, MODEL_VERSION

DEFAULT_MODEL = model_path()
DEFAULT_LABELS = labels_path()
DEFAULT_KNOWLEDGE_BASE = knowledge_base_path()
FEEDBACK_SAVED_MESSAGE = "Thanks — feedback saved locally."

STATUS_LABELS = {
    "accepted": "Result accepted",
    "ambiguous": "Similar possibilities detected",
    "uncertain": "Unable to identify reliably",
    "quality_rejected": "Image quality too low",
}
STATUS_ICONS = {
    "accepted": "✓",
    "ambiguous": "!",
    "uncertain": "?",
    "quality_rejected": "⚠",
}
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
.hero h1 { margin-bottom: 0.25rem; font-size: clamp(1.6rem, 5vw, 2.4rem); }
.offline-badge { display: inline-block; border: 1px solid #276749; color: #276749; border-radius: 999px; padding: 0.15rem 0.7rem; font-weight: 700; font-size: 0.85rem; margin-bottom: 0.6rem; }
.offline-note { border: 1px solid var(--border-color-primary); border-radius: 12px; padding: 0.8rem 1rem; margin: 0.5rem 0 1rem; }
.result-card { border: 1px solid var(--border-color-primary); border-radius: 14px; padding: 1rem 1.1rem; margin-bottom: 0.75rem; }
.result-card h2 { margin: 0.2rem 0 0.35rem; font-size: clamp(1.7rem, 4vw, 2.6rem); line-height: 1.15; }
.result-card p { margin: 0.25rem 0; }
.confidence-figure { font-size: clamp(1.6rem, 4vw, 2.4rem); font-weight: 700; margin: 0.35rem 0; }
.status-pill { display: inline-block; font-weight: 700; letter-spacing: 0.03em; text-transform: uppercase; font-size: 0.8rem; margin-bottom: 0.35rem; }
.status-accepted { border-left: 6px solid #2f855a; background: rgba(47, 133, 90, 0.08); }
.status-accepted .status-pill { color: #276749; }
.status-ambiguous { border-left: 6px solid #b7791f; background: rgba(183, 121, 31, 0.1); }
.status-ambiguous .status-pill { color: #975a16; }
.status-uncertain { border-left: 6px solid #c53030; background: rgba(197, 48, 48, 0.08); }
.status-uncertain .status-pill { color: #c53030; }
.status-quality_rejected { border-left: 6px solid #718096; background: rgba(113, 128, 150, 0.12); }
.status-quality_rejected .status-pill { color: #4a5568; }
.ambiguous-banner { background: rgba(183, 121, 31, 0.12); border-radius: 10px; padding: 0.6rem 0.8rem; margin-bottom: 0.6rem; }
.prediction-row { display: grid; grid-template-columns: 1fr auto; gap: 0.75rem; padding: 0.5rem 0; border-bottom: 1px solid var(--border-color-primary); }
.prediction-row:last-child { border-bottom: 0; }
.small-muted { opacity: 0.76; font-size: 0.92rem; }
.app-footer { opacity: 0.65; font-size: 0.85rem; text-align: center; margin-top: 1rem; }
@media (max-width: 640px) {
  .gradio-container { padding: 0 0.5rem; }
  .result-card { padding: 0.85rem; }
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


def _format_footer() -> str:
    return (
        f'<div class="app-footer">{_escape(APP_NAME)} v{_escape(APP_VERSION)}'
        f" · model {_escape(MODEL_VERSION)}</div>"
    )


def offline_theme() -> gr.themes.Soft:
    """System fonts only, so the UI does not request a font CDN."""
    return gr.themes.Soft(
        font=["ui-sans-serif", "system-ui", "sans-serif"],
        font_mono=["ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
    )


def _without_remote_example(
    component: gr.components.Component,
) -> gr.components.Component:
    """Keep Gradio's built-in frontend, but do not advertise a remote example file."""
    component.example_payload = lambda: None  # type: ignore[method-assign]
    component.example_value = lambda: None  # type: ignore[method-assign]
    return component


def _format_quality_rejection(quality: ImageQualityResult) -> str:
    reasons = _format_list(quality.reasons)
    return f"""
    <div class="result-card status-quality_rejected" data-status="quality_rejected">
      <div class="status-pill">{STATUS_ICONS["quality_rejected"]} {_escape(STATUS_LABELS["quality_rejected"])}</div>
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
    pill = f"{STATUS_ICONS.get(status, '•')} {_escape(STATUS_LABELS.get(status, status.title()))}"
    timing = f'<p class="small-muted">Processed in {float(result["inference_ms"]):.1f} ms</p>'
    if status == "uncertain":
        body = f"""
      <h2>Not a diagnosis</h2>
      <p><strong>Why:</strong> The best guess was only {confidence:.1f}% confident, which is too low to identify this photo.</p>
      <p>Retake the photo. The ranked guesses below are for reference only and are not a diagnosis.</p>
        """
    elif status == "ambiguous":
        body = f"""
      <h2>More than one condition is plausible</h2>
      <p>The leading confidence is {confidence:.1f}%, and the next guess is only {margin:.1f} points behind. Take another photo before relying on this result.</p>
      <p>Any guidance below is a starting point, not a confirmed diagnosis.</p>
        """
    else:
        body = f"""
      <p class="small-muted">Plant</p>
      <h2>{_escape(result["plant"])}</h2>
      <p class="small-muted">Condition</p>
      <h2>{_escape(result["condition"])}</h2>
      <p class="confidence-figure">{confidence:.1f}% confidence</p>
      <p>This is the model's best match, and it cleared the confidence check.</p>
      <p class="small-muted">Gap between the top two guesses: {margin:.1f} percentage points</p>
        """
    return f"""
    <div class="result-card status-{_escape(status)}" data-status="{_escape(status)}">
      <div class="status-pill">{pill}</div>
      {body}
      {timing}
    </div>
    """


def _format_predictions(
    predictions: list[dict[str, Any]], *, note: str | None = None
) -> str:
    rows = []
    for index, prediction in enumerate(predictions, start=1):
        rows.append(
            f'<div class="prediction-row"><div><strong>{index}. {_escape(prediction["plant"])} — {_escape(prediction["condition"])}</strong></div><div>{float(prediction["confidence"]) * 100:.1f}%</div></div>'
        )
    heading = "Top predictions" + (
        f" <span class='small-muted'>({_escape(note)})</span>" if note else ""
    )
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

    severity = SEVERITY_LABELS.get(
        str(entry.get("severity", "")).lower(),
        str(entry.get("severity", "Not specified")).title(),
    )
    banner = ""
    steps_heading = "Recommended next steps"
    severity_label = "Severity"
    if status == "ambiguous":
        banner = (
            '<div class="ambiguous-banner"><strong>Multiple conditions are plausible.</strong> '
            "Treat this guidance as a starting point, not a confirmed diagnosis, and take another photo."
            "</div>"
        )
        steps_heading = "Possible next steps"
        severity_label = "Reported severity, not confirmed"

    return f"""
    {banner}
    <div class="result-card"><h3>About this result</h3><p><strong>{_escape(severity_label)}:</strong> {_escape(severity)}</p><p>{_escape(entry.get("summary", "No summary available."))}</p></div>
    <div class="result-card"><h3>Common signs</h3>{_format_list(entry.get("common_signs"))}</div>
    <div class="result-card"><h3>{_escape(steps_heading)}</h3>{_format_list(entry.get("recommended_actions"))}</div>
    <div class="result-card"><h3>Photo advice</h3>{_format_list(entry.get("photo_advice"))}</div>
    <div class="result-card"><h3>Important limitation</h3><p>{_escape(entry.get("disclaimer", "Image-based identification may be incorrect."))}</p></div>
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

    try:
        loaded, quality = screen_image(image)
    except (ValueError, TypeError, OSError) as exc:
        raise gr.Error(str(exc)) from exc

    if not quality.accepted:
        log_prediction(
            quality_rejection_payload(quality),
            quality_metrics=quality.metrics,
            enabled=logging_enabled,
        )
        return _format_quality_rejection(quality), "", "", None, False

    try:
        classifier = load_runtime(
            model_path,
            labels_path,
            knowledge_base_path,
            minimum_confidence,
            minimum_margin,
            threads,
        )
        result = classifier.predict(loaded, top_k=3)
    except (FileNotFoundError, ValueError, TypeError, OSError) as exc:
        raise gr.Error(str(exc)) from exc
    except RuntimeError as exc:
        raise gr.Error(f"Inference failed: {exc}") from exc
    except Exception as exc:
        raise gr.Error(f"Analysis failed: {exc}") from exc

    result["quality_metrics"] = dict(quality.metrics)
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


def _shown(visible: bool) -> dict[str, Any]:
    return gr.update(visible=visible)


def clear_outputs() -> tuple[Any, ...]:
    hidden = _shown(False)
    return (
        None,
        "",
        "",
        "",
        None,
        hidden,
        hidden,
        hidden,
        hidden,
        hidden,
        hidden,
        "",
    )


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
    model_path, labels_path, knowledge_base_path = map(
        str, (model_path, labels_path, knowledge_base_path)
    )
    classes = load_supported_classes(labels_path)

    def run(image: Image.Image | None):
        result_html, predictions_html, guidance_html, state, show_feedback = (
            analyze_image(
                image,
                model_path=model_path,
                labels_path=labels_path,
                knowledge_base_path=knowledge_base_path,
                minimum_confidence=minimum_confidence,
                minimum_margin=minimum_margin,
                threads=threads,
                logging_enabled=logging_enabled,
            )
        )
        shown = _shown(show_feedback)
        hidden = _shown(False)
        return (
            result_html,
            predictions_html,
            guidance_html,
            state,
            shown,
            shown,
            shown,
            shown,
            hidden,
            hidden,
            "",
        )

    def _save_feedback(
        state: dict[str, Any], feedback: str, correct_label: str | None = None
    ) -> str:
        try:
            record_feedback(state, feedback, correct_label=correct_label)
        except OSError as exc:
            return f"Could not save feedback on this computer: {exc}"
        log_prediction(
            state,
            quality_metrics=state.get("quality_metrics"),
            feedback=feedback,
            enabled=logging_enabled,
        )
        return FEEDBACK_SAVED_MESSAGE

    def on_correct(state: dict[str, Any] | None):
        if state is None:
            return "", gr.update(visible=False), gr.update(visible=False)
        return (
            _save_feedback(state, "correct"),
            gr.update(visible=False),
            gr.update(visible=False),
        )

    def on_not_sure(state: dict[str, Any] | None):
        if state is None:
            return "", gr.update(visible=False), gr.update(visible=False)
        return (
            _save_feedback(state, "not_sure"),
            gr.update(visible=False),
            gr.update(visible=False),
        )

    def on_incorrect(state: dict[str, Any] | None):
        if state is None:
            return gr.update(visible=False), gr.update(visible=False), ""
        return gr.update(visible=True), gr.update(visible=True), ""

    def on_submit_correction(state: dict[str, Any] | None, correct_label: str | None):
        if state is None:
            return "", gr.update(visible=False), gr.update(visible=False)
        message = _save_feedback(
            state, "incorrect", correct_label=correct_label or None
        )
        return message, gr.update(visible=False), gr.update(visible=False)

    def on_export_feedback():
        try:
            target = export_feedback_csv()
        except OSError as exc:
            return None, f"Could not export feedback: {exc}"
        return str(
            target
        ), "Feedback CSV saved on this computer. Use the download link to keep a copy."

    with gr.Blocks(title=APP_NAME, analytics_enabled=False) as demo:
        gr.Markdown(
            '<div class="hero"><span class="offline-badge">Offline</span>'
            f"<h1>{APP_NAME}</h1>"
            "<p>Check a cassava, corn, pepper, or tomato leaf on this computer. "
            "No internet and no account required.</p></div>"
        )
        gr.Markdown(
            '<div class="offline-note"><strong>Offline mode:</strong> Images stay on this computer. '
            "The app does not upload them or call an external AI service.</div>"
        )
        with gr.Row(equal_height=False):
            with gr.Column(scale=5):
                image_input = _without_remote_example(
                    gr.Image(
                        label="Leaf image",
                        type="pil",
                        sources=["upload", "webcam", "clipboard"],
                        image_mode="RGB",
                        height=430,
                    )
                )
                with gr.Row():
                    analyze_button = gr.Button(
                        "Analyze leaf", variant="primary", scale=2
                    )
                    clear_button = gr.Button("Analyze another image", scale=1)
                gr.Markdown(
                    "**Photo tips:** Use natural light, keep one leaf in focus, include the affected area, "
                    "and avoid heavy shadows or blur.\n\n"
                    "Photos of hands, faces, soil, paper, indoor objects, flowers, or crops outside the "
                    "supported list can be unreliable. A low-confidence result is not a diagnosis."
                )
                with gr.Accordion("Supported crops & conditions", open=False):
                    gr.HTML(_format_supported_crops(labels_path))
            with gr.Column(scale=6):
                result_output = gr.HTML()
                predictions_output = gr.HTML()

        guidance_output = gr.HTML()

        feedback_state = gr.State(value=None)
        feedback_prompt = gr.Markdown("**Was this result useful?**", visible=False)
        with gr.Row():
            correct_button = gr.Button("Correct", visible=False)
            incorrect_button = gr.Button("Incorrect", visible=False)
            not_sure_button = gr.Button("Not sure", visible=False)
        correct_label_dropdown = gr.Dropdown(
            choices=classes, label="What is the correct label?", visible=False
        )
        submit_correction_button = gr.Button("Submit correction", visible=False)
        export_feedback_button = gr.Button("Export feedback CSV")
        export_feedback_file = _without_remote_example(
            gr.File(label="Feedback CSV", interactive=False)
        )
        feedback_confirmation = gr.Markdown("")

        gr.Markdown(
            "---\nThis prototype only covers the crops and conditions listed above. "
            "Other plants may produce unreliable results. A prediction is not a definitive diagnosis. "
            "Confirm serious, spreading, or high-impact cases with a qualified agricultural professional."
        )
        gr.HTML(_format_footer())

        feedback_outputs = [
            result_output,
            predictions_output,
            guidance_output,
            feedback_state,
            feedback_prompt,
            correct_button,
            incorrect_button,
            not_sure_button,
            correct_label_dropdown,
            submit_correction_button,
            feedback_confirmation,
        ]
        analyze_button.click(
            run,
            [image_input],
            feedback_outputs,
            api_name="analyze",
        )
        clear_button.click(
            clear_outputs,
            [],
            [image_input, *feedback_outputs],
        )
        correct_button.click(
            on_correct,
            [feedback_state],
            [feedback_confirmation, correct_label_dropdown, submit_correction_button],
        )
        not_sure_button.click(
            on_not_sure,
            [feedback_state],
            [feedback_confirmation, correct_label_dropdown, submit_correction_button],
        )
        incorrect_button.click(
            on_incorrect,
            [feedback_state],
            [correct_label_dropdown, submit_correction_button, feedback_confirmation],
        )
        submit_correction_button.click(
            on_submit_correction,
            [feedback_state, correct_label_dropdown],
            [feedback_confirmation, correct_label_dropdown, submit_correction_button],
        )
        export_feedback_button.click(
            on_export_feedback,
            [],
            [export_feedback_file, feedback_confirmation],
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
    parser.add_argument(
        "--no-logging", action="store_true", help="Disable local prediction logging."
    )
    return parser.parse_args()


def launch_settings(*, port: int, open_browser: bool) -> dict[str, Any]:
    return {
        "server_name": "127.0.0.1",
        "server_port": port,
        "share": False,
        "inbrowser": open_browser,
        "show_error": True,
        "theme": offline_theme(),
        "css": APP_CSS,
    }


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
        raise SystemExit(1) from exc

    demo = build_app(
        model_path=args.model,
        labels_path=args.labels,
        knowledge_base_path=args.knowledge_base,
        minimum_confidence=args.minimum_confidence,
        minimum_margin=args.minimum_margin,
        threads=args.threads,
        logging_enabled=not args.no_logging,
    )
    demo.launch(**launch_settings(port=args.port, open_browser=args.open_browser))


if __name__ == "__main__":
    main()
