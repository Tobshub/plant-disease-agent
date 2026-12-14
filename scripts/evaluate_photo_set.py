"""Run licensed originals and degraded copies through the real pipeline.

    python -m scripts.evaluate_photo_set

Writes ``docs/licensed_photo_results.md`` and ``docs/licensed_photo_results.json``.
Quality failures stop before ONNX inference, matching the app.
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

from app.image_quality import (
    BRIGHT_MEAN_MIN,
    GREEN_LEAF_FRACTION_MIN,
    assess_image_quality,
    green_leaf_fraction,
)
from app.inference import PlantDiseaseClassifier, Thresholds
from app.paths import labels_path, model_path
from scripts.make_degraded_images import VARIANTS

ROOT = Path(__file__).resolve().parents[1]
LICENSED = ROOT / "data" / "test_images" / "licensed"
ORIGINALS = LICENSED / "originals"
DEGRADED = LICENSED / "degraded"
REPORT_MD = ROOT / "docs" / "licensed_photo_results.md"
REPORT_JSON = ROOT / "docs" / "licensed_photo_results.json"


def _top3(result: dict) -> str:
    predictions = result.get("predictions") or []
    if not predictions:
        return ""
    return "; ".join(
        f"{item['label']} {float(item['confidence']) * 100:.1f}%"
        for item in predictions[:3]
    )


def _match(record: dict, result: dict) -> str:
    expected = record.get("expected_label")
    role = record.get("role")
    status = result["status"]
    if status == "quality_rejected":
        return "quality_rejected"
    top = (result.get("predictions") or [{}])[0].get("label")
    labels = [item["label"] for item in result.get("predictions") or []]
    if role == "out_of_domain":
        return "wrongly_accepted" if status == "accepted" else status
    if role == "in_domain_untrained_condition":
        return f"untrained_condition/{status}"
    if not expected:
        return status
    if status == "accepted" and top == expected:
        return "accepted_correct_top1"
    if expected in labels:
        return f"expected_in_top3/{status}"
    return f"miss/{status}"


def evaluate_image(classifier: PlantDiseaseClassifier, path: Path) -> dict:
    image = Image.open(path).convert("RGB")
    quality = assess_image_quality(image)
    payload: dict = {
        "quality_accepted": quality.accepted,
        "quality_reasons": list(quality.reasons),
        "blur_variance": round(quality.metrics["blur_variance"], 2),
        "mean_brightness": round(quality.metrics["mean_brightness"], 2),
        "green_fraction": round(green_leaf_fraction(image), 3),
    }
    if not quality.accepted:
        payload["status"] = "quality_rejected"
        payload["predictions"] = []
        payload["confidence"] = None
        return payload
    result = classifier.predict(image, top_k=3)
    payload["status"] = result["status"]
    payload["confidence"] = result["confidence"]
    payload["predictions"] = [
        {"label": item["label"], "confidence": item["confidence"]}
        for item in result["predictions"]
    ]
    return payload


def _rows_for_record(record: dict, classifier: PlantDiseaseClassifier) -> list[dict]:
    original = ROOT / record["file"]
    rows = []
    paths = [original] + [
        DEGRADED / f"{record['id']}__{name}.jpg" for name, _transform in VARIANTS
    ]
    for path in paths:
        variant = "original" if path == original else path.stem.split("__", 1)[1]
        if not path.exists():
            raise FileNotFoundError(path)
        outcome = evaluate_image(classifier, path)
        outcome.update(
            {
                "id": record["id"],
                "variant": variant,
                "role": record["role"],
                "expected_label": record.get("expected_label"),
                "checklist": record.get("checklist") or "",
                "file": path.relative_to(ROOT).as_posix(),
            }
        )
        outcome["verdict"] = _match(record, outcome)
        rows.append(outcome)
    return rows


def _markdown(rows: list[dict], records: list[dict]) -> str:
    originals = [row for row in rows if row["variant"] == "original"]
    leaf_rows = [
        row for row in originals if row["role"] == "in_domain" and row["expected_label"]
    ]
    accepted_correct = [
        row for row in leaf_rows if row["verdict"] == "accepted_correct_top1"
    ]
    top3 = [
        row
        for row in leaf_rows
        if row["verdict"] == "accepted_correct_top1"
        or row["verdict"].startswith("expected_in_top3")
    ]
    degraded = [row for row in rows if row["variant"] != "original"]
    severe = [
        row
        for row in degraded
        if row["variant"]
        in {
            "gauss_r8",
            "gauss_r16",
            "motion_35",
            "dark_0.18",
            "over_2.4",
            "low_contrast",
            "tiny_40",
        }
    ]
    severe_rejected = [row for row in severe if row["status"] == "quality_rejected"]
    ood = [row for row in originals if row["role"] == "out_of_domain"]
    ood_accepted = [row for row in ood if row["status"] == "accepted"]

    lines = [
        "# Licensed photo evaluation",
        "",
        "Internet photographs from Wikimedia Commons, plus degraded copies made",
        "by `scripts/make_degraded_images.py`. These are not phone shots.",
        "Quality rejection stops the pipeline before the model runs.",
        "",
        f"Brightness is rejected at a mean of {BRIGHT_MEAN_MIN:.0f} or above.",
        f"Frames with a green-leaf pixel share below {GREEN_LEAF_FRACTION_MIN:.2f}",
        "are rejected before inference. Laplacian blur stays at 40 because a",
        "sharp corn close-up in this set measures only about 64.",
        "",
        "## Summary",
        "",
        f"- In-domain leaf originals with an exact trained class: {len(leaf_rows)}",
        f"- Accepted and correct top-1: {len(accepted_correct)}",
        f"- Expected class in top-3 (including correct accepted top-1): {len(top3)}",
        f"- Severe degraded copies: {len(severe)}; quality-rejected: {len(severe_rejected)}",
        f"- Out-of-domain originals: {len(ood)}; wrongly accepted: {len(ood_accepted)}",
        "",
        "Severe degradations are Gaussian radius 8 and 16, motion length 35,",
        "18% brightness, 2.4x exposure, low contrast, and a 40-pixel thumbnail.",
        "A mild Gaussian radius of 3 and 45% brightness are reported in the table",
        "but are not counted as failures when they still pass.",
        "",
        "## Originals",
        "",
        "| Image | Quality | Status | Top-3 | Expected | Result | Green |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in originals:
        reasons = "; ".join(row["quality_reasons"]) or "pass"
        lines.append(
            "| `{id}` | {reasons} | {status} | {top} | {expected} | {verdict} | {green:.2f} |".format(
                id=row["id"],
                reasons=reasons.replace("|", "/"),
                status=row["status"],
                top=_top3(row).replace("|", "/"),
                expected=row.get("expected_label") or "—",
                verdict=row["verdict"],
                green=row["green_fraction"],
            )
        )
    lines.extend(
        [
            "",
            "## Degraded copies",
            "",
            "| Image | Variant | Quality | Status | Top-3 | Result |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in degraded:
        reasons = "; ".join(row["quality_reasons"]) or "pass"
        lines.append(
            "| `{id}` | {variant} | {reasons} | {status} | {top} | {verdict} |".format(
                id=row["id"],
                variant=row["variant"],
                reasons=reasons.replace("|", "/"),
                status=row["status"],
                top=_top3(row).replace("|", "/"),
                verdict=row["verdict"],
            )
        )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    records = json.loads((LICENSED / "sources.json").read_text(encoding="utf-8"))
    classifier = PlantDiseaseClassifier(
        model_path(), labels_path(), thresholds=Thresholds()
    )
    rows: list[dict] = []
    for record in records:
        rows.extend(_rows_for_record(record, classifier))
    REPORT_JSON.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    REPORT_MD.write_text(_markdown(rows, records), encoding="utf-8")
    print(f"Wrote {REPORT_MD} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
