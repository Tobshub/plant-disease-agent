from __future__ import annotations

import json
from pathlib import Path

from app.inference import split_label


def load_supported_classes(labels_path: str | Path) -> list[str]:
    payload = json.loads(Path(labels_path).read_text(encoding="utf-8"))
    classes = payload.get("classes")
    if not isinstance(classes, list) or not classes:
        raise ValueError("Labels file must contain a non-empty 'classes' array")
    return classes


def group_labels_by_plant(classes: list[str]) -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = {}
    for label in classes:
        plant, condition = split_label(label)
        grouped.setdefault(plant, []).append(condition)
    return grouped
