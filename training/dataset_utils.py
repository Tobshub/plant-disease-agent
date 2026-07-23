from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence


COLUMN_CANDIDATES: dict[str, tuple[str, ...]] = {
    "image": ("image", "img", "photo", "picture", "file"),
    "plant": ("plant", "crop", "species", "host", "plant_name", "crop_name"),
    "condition": (
        "state",
        "disease",
        "condition",
        "status",
        "label_name",
        "disease_name",
        "class_name",
    ),
    "source": ("source", "dataset", "origin", "collection", "data_source"),
    "label": ("label", "labels", "class", "target", "category"),
}


@dataclass(frozen=True)
class ResolvedColumns:
    image: str | None
    plant: str | None
    condition: str | None
    source: str | None
    label: str | None

    def to_dict(self) -> dict[str, str | None]:
        return {
            "image": self.image,
            "plant": self.plant,
            "condition": self.condition,
            "source": self.source,
            "label": self.label,
        }


def normalize_text(value: Any) -> str:
    """Normalize a label component into a stable, readable slug."""
    if value is None:
        return "unknown"
    text = str(value).strip().lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return re.sub(r"_+", "_", text).strip("_") or "unknown"


def combined_label(plant: Any, condition: Any) -> str:
    return f"{normalize_text(plant)}___{normalize_text(condition)}"


def _match_column(columns: Sequence[str], candidates: Iterable[str]) -> str | None:
    normalized = {normalize_text(column): column for column in columns}
    for candidate in candidates:
        if normalize_text(candidate) in normalized:
            return normalized[normalize_text(candidate)]
    return None


def resolve_columns(
    columns: Sequence[str], overrides: Mapping[str, str | None] | None = None
) -> ResolvedColumns:
    overrides = overrides or {}

    def resolve(role: str) -> str | None:
        override = overrides.get(role)
        if override:
            if override not in columns:
                raise ValueError(
                    f"Column override {override!r} for {role!r} was not found. "
                    f"Available columns: {list(columns)}"
                )
            return override
        return _match_column(columns, COLUMN_CANDIDATES[role])

    return ResolvedColumns(
        image=resolve("image"),
        plant=resolve("plant"),
        condition=resolve("condition"),
        source=resolve("source"),
        label=resolve("label"),
    )


def decode_class_label(feature: Any, value: Any) -> Any:
    """Turn a Hugging Face ClassLabel integer into its human-readable name."""
    names = getattr(feature, "names", None)
    if names is not None and isinstance(value, int) and 0 <= value < len(names):
        return names[value]
    return value


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
