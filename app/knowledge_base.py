from __future__ import annotations

import json
from collections.abc import Iterable
from copy import deepcopy
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = {
    "plant",
    "condition",
    "summary",
    "common_signs",
    "recommended_actions",
    "photo_advice",
    "disclaimer",
}

FALLBACK_ENTRY: dict[str, Any] = {
    "plant": "Unknown",
    "condition": "Unsupported result",
    "summary": "No reviewed offline guidance is available for this model label.",
    "common_signs": [],
    "recommended_actions": [
        "Retake a clear photo of one leaf in natural light.",
        "Consult a local agricultural extension officer if symptoms are serious or spreading.",
    ],
    "photo_advice": [
        "Fill most of the frame with one leaf.",
        "Photograph both sides of the leaf where possible.",
    ],
    "disclaimer": "Image-based identification may be incorrect and does not replace an in-person crop assessment.",
    "severity": "unknown",
    "is_healthy": False,
}


class KnowledgeBase:
    """Load and validate reviewed, fully offline disease guidance."""

    def __init__(
        self, path: str | Path, *, expected_labels: Iterable[str] | None = None
    ) -> None:
        self.path = Path(path)
        if not self.path.exists():
            raise FileNotFoundError(f"Knowledge-base file not found: {self.path}")

        with self.path.open(encoding="utf-8") as file:
            payload = json.load(file)

        if not isinstance(payload, dict):
            raise ValueError(
                "Knowledge base must be a JSON object keyed by model label"
            )

        self.entries: dict[str, dict[str, Any]] = payload
        self._validate_entries()
        if expected_labels is not None:
            self.validate_coverage(expected_labels)

    @classmethod
    def from_labels_file(
        cls,
        path: str | Path,
        labels_path: str | Path,
    ) -> KnowledgeBase:
        with Path(labels_path).open(encoding="utf-8") as file:
            labels_payload = json.load(file)
        classes = labels_payload.get("classes")
        if not isinstance(classes, list) or not classes:
            raise ValueError("Labels file must contain a non-empty 'classes' array")
        return cls(path, expected_labels=classes)

    def _validate_entries(self) -> None:
        for label, entry in self.entries.items():
            if not isinstance(label, str) or not label:
                raise ValueError("Knowledge-base labels must be non-empty strings")
            if not isinstance(entry, dict):
                raise ValueError(
                    f"Knowledge-base entry for {label!r} must be an object"
                )

            missing = sorted(REQUIRED_FIELDS - entry.keys())
            if missing:
                raise ValueError(
                    f"Knowledge-base entry {label!r} is missing: {', '.join(missing)}"
                )

            for list_field in ("common_signs", "recommended_actions", "photo_advice"):
                value = entry[list_field]
                if not isinstance(value, list) or not all(
                    isinstance(item, str) for item in value
                ):
                    raise ValueError(
                        f"{label!r}.{list_field} must be an array of strings"
                    )

    def validate_coverage(self, expected_labels: Iterable[str]) -> None:
        expected = set(expected_labels)
        actual = set(self.entries)
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        if missing or extra:
            details = []
            if missing:
                details.append(f"missing labels: {', '.join(missing)}")
            if extra:
                details.append(f"unexpected labels: {', '.join(extra)}")
            raise ValueError("Knowledge-base coverage mismatch: " + "; ".join(details))

    def get(self, label: str) -> dict[str, Any]:
        entry = self.entries.get(label)
        if entry is None:
            fallback = deepcopy(FALLBACK_ENTRY)
            fallback["label"] = label
            return fallback
        result = deepcopy(entry)
        result["label"] = label
        return result

    def enrich_prediction(self, prediction: dict[str, Any]) -> dict[str, Any]:
        enriched = dict(prediction)
        label = prediction.get("predictions", [{}])[0].get("label")
        if not isinstance(label, str):
            enriched["guidance"] = self.get("unknown")
            return enriched
        enriched["guidance"] = self.get(label)
        return enriched

    def __len__(self) -> int:
        return len(self.entries)
