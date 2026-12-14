from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.paths import feedback_csv_path, feedback_path

DEFAULT_FEEDBACK_PATH = feedback_path()
DEFAULT_FEEDBACK_CSV_PATH = feedback_csv_path()
VALID_FEEDBACK_VALUES = {"correct", "incorrect", "not_sure"}


def record_feedback(
    result: dict[str, Any],
    feedback: str,
    *,
    correct_label: str | None = None,
    path: str | Path = DEFAULT_FEEDBACK_PATH,
) -> dict[str, Any]:
    if feedback not in VALID_FEEDBACK_VALUES:
        raise ValueError(f"feedback must be one of {sorted(VALID_FEEDBACK_VALUES)}")

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "prediction": result["predictions"][0]["label"],
        "confidence": result["predictions"][0]["confidence"],
        "top_three": [p["label"] for p in result["predictions"]],
        "status": result["status"],
        "feedback": feedback,
        "correct_label": correct_label,
    }

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")

    return record


def export_feedback_csv(
    jsonl_path: str | Path = DEFAULT_FEEDBACK_PATH,
    csv_path: str | Path = DEFAULT_FEEDBACK_CSV_PATH,
) -> Path:
    source = Path(jsonl_path)
    target = Path(csv_path)
    target.parent.mkdir(parents=True, exist_ok=True)

    records: list[dict[str, Any]] = []
    if source.exists():
        for line in source.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                records.append(json.loads(line))

    fieldnames = [
        "timestamp",
        "prediction",
        "confidence",
        "top_three",
        "status",
        "feedback",
        "correct_label",
    ]
    with target.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            row = dict(record)
            row["top_three"] = ";".join(row.get("top_three") or [])
            writer.writerow(row)

    return target
