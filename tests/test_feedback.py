from __future__ import annotations

import csv
import json

import pytest

from app.feedback import export_feedback_csv, record_feedback
from app.logging_utils import log_prediction


def _sample_result() -> dict:
    return {
        "status": "accepted",
        "confidence": 0.92,
        "inference_ms": 5.2,
        "predictions": [
            {"label": "tomato___late_blight", "confidence": 0.92},
            {"label": "pepper___bacterial_spot", "confidence": 0.05},
        ],
    }


def test_record_feedback_does_not_store_an_image(tmp_path) -> None:
    path = tmp_path / "feedback.jsonl"
    record = record_feedback(
        _sample_result(), "incorrect", correct_label="tomato___healthy", path=path
    )
    assert "image" not in record
    assert "image_bytes" not in record
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert "image" not in saved


def test_record_feedback_writes_expected_fields(tmp_path) -> None:
    path = tmp_path / "feedback.jsonl"
    record = record_feedback(_sample_result(), "correct", path=path)

    assert record["prediction"] == "tomato___late_blight"
    assert record["confidence"] == pytest.approx(0.92)
    assert record["status"] == "accepted"
    assert record["feedback"] == "correct"
    assert record["correct_label"] is None

    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["prediction"] == "tomato___late_blight"


def test_record_feedback_rejects_invalid_value(tmp_path) -> None:
    with pytest.raises(ValueError):
        record_feedback(_sample_result(), "maybe", path=tmp_path / "feedback.jsonl")


def test_record_feedback_stores_correct_label_on_incorrect(tmp_path) -> None:
    path = tmp_path / "feedback.jsonl"
    record = record_feedback(
        _sample_result(), "incorrect", correct_label="tomato___healthy", path=path
    )
    assert record["correct_label"] == "tomato___healthy"


def test_export_feedback_csv_round_trip(tmp_path) -> None:
    jsonl_path = tmp_path / "feedback.jsonl"
    record_feedback(_sample_result(), "correct", path=jsonl_path)
    record_feedback(
        _sample_result(), "incorrect", correct_label="tomato___healthy", path=jsonl_path
    )

    csv_path = export_feedback_csv(jsonl_path, tmp_path / "feedback.csv")
    with csv_path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 2
    assert rows[0]["prediction"] == "tomato___late_blight"
    assert "top_three" in rows[0]


def test_log_prediction_writes_record(tmp_path) -> None:
    path = tmp_path / "predictions.jsonl"
    log_prediction(
        _sample_result(), quality_metrics={"blur_variance": 100.0}, path=path
    )

    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    record = json.loads(lines[0])
    assert record["predicted_label"] == "tomato___late_blight"
    assert record["image_quality_metrics"]["blur_variance"] == 100.0
    assert record["app_version"] == "0.1.0"
    assert record["model_version"] == "leafwise-24-fp32-v2"
    assert "image" not in record


def test_log_prediction_disabled_is_noop(tmp_path) -> None:
    path = tmp_path / "predictions.jsonl"
    log_prediction(_sample_result(), enabled=False, path=path)
    assert not path.exists()


def test_log_prediction_write_failure_does_not_raise(tmp_path) -> None:
    blocked = tmp_path / "blocked"
    blocked.write_text("not a directory")
    path = blocked / "sub" / "predictions.jsonl"
    log_prediction(_sample_result(), path=path)
