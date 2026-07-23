from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

from datasets import Dataset, DatasetDict, IterableDataset, IterableDatasetDict, load_dataset
from PIL import Image
from tqdm import tqdm

try:
    from training.dataset_utils import (
        combined_label,
        decode_class_label,
        normalize_text,
        resolve_columns,
        write_json,
    )
except ModuleNotFoundError:  # Allows: python training/inspect_dataset.py
    from dataset_utils import (  # type: ignore
        combined_label,
        decode_class_label,
        normalize_text,
        resolve_columns,
        write_json,
    )

DATASET_ID = "cqin/unified_plant_disease"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Inspect a Hugging Face plant-disease dataset and produce class/source reports."
    )
    parser.add_argument("--dataset-id", default=DATASET_ID)
    parser.add_argument("--config", default=None, help="Optional Hugging Face dataset config name")
    parser.add_argument("--revision", default=None)
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/inspection"))
    parser.add_argument("--streaming", action="store_true", help="Avoid downloading the full dataset")
    parser.add_argument(
        "--max-examples-per-split",
        type=int,
        default=None,
        help="Useful for a fast smoke test; omit for complete counts",
    )
    parser.add_argument("--image-column", default=None)
    parser.add_argument("--plant-column", default=None)
    parser.add_argument("--condition-column", default=None)
    parser.add_argument("--source-column", default=None)
    parser.add_argument("--label-column", default=None)
    parser.add_argument(
        "--verify-images",
        action="store_true",
        help="Decode each image and report unreadable records (slower)",
    )
    return parser.parse_args()


def iter_splits(dataset: Any) -> Iterable[tuple[str, Any]]:
    if isinstance(dataset, (DatasetDict, IterableDatasetDict)):
        yield from dataset.items()
    elif isinstance(dataset, (Dataset, IterableDataset)):
        yield "train", dataset
    else:
        raise TypeError(f"Unsupported dataset object: {type(dataset)!r}")


def get_feature(split: Any, column: str | None) -> Any:
    if not column:
        return None
    features = getattr(split, "features", None)
    return features.get(column) if features else None


def validate_image(value: Any) -> bool:
    try:
        if isinstance(value, Image.Image):
            value.verify()
            return True
        if isinstance(value, dict):
            if value.get("bytes") is not None:
                from io import BytesIO

                with Image.open(BytesIO(value["bytes"])) as image:
                    image.verify()
                return True
            if value.get("path"):
                with Image.open(value["path"]) as image:
                    image.verify()
                return True
        if isinstance(value, (str, Path)):
            with Image.open(value) as image:
                image.verify()
            return True
    except Exception:
        return False
    return False


def save_counter(path: Path, fieldnames: list[str], rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    dataset = load_dataset(
        args.dataset_id,
        args.config,
        revision=args.revision,
        streaming=args.streaming,
    )

    overrides = {
        "image": args.image_column,
        "plant": args.plant_column,
        "condition": args.condition_column,
        "source": args.source_column,
        "label": args.label_column,
    }

    class_counts: Counter[tuple[str, str, str]] = Counter()
    plant_counts: Counter[str] = Counter()
    condition_counts: Counter[str] = Counter()
    source_counts: Counter[str] = Counter()
    split_counts: Counter[str] = Counter()
    class_sources: dict[str, Counter[str]] = defaultdict(Counter)
    schema_report: dict[str, Any] = {}
    corrupt_images: list[dict[str, Any]] = []

    for split_name, split in iter_splits(dataset):
        columns = list(getattr(split, "column_names", []) or getattr(split, "features", {}).keys())
        resolved = resolve_columns(columns, overrides)
        schema_report[split_name] = {
            "columns": columns,
            "resolved_columns": resolved.to_dict(),
            "features": {name: str(feature) for name, feature in getattr(split, "features", {}).items()},
        }

        if not resolved.plant and not resolved.label:
            raise RuntimeError(
                "Could not identify a plant column or fallback label column. "
                f"Inspect {args.output_dir / 'dataset_schema.json'} and rerun with --plant-column/--label-column."
            )
        if not resolved.condition and not resolved.label:
            raise RuntimeError(
                "Could not identify a condition column or fallback label column. "
                f"Inspect {args.output_dir / 'dataset_schema.json'} and rerun with --condition-column/--label-column."
            )

        features = getattr(split, "features", {})
        progress = tqdm(split, desc=f"Inspecting {split_name}", unit=" rows")
        for index, row in enumerate(progress):
            if args.max_examples_per_split is not None and index >= args.max_examples_per_split:
                break

            if resolved.plant and resolved.condition:
                plant_raw = decode_class_label(features.get(resolved.plant), row.get(resolved.plant))
                condition_raw = decode_class_label(features.get(resolved.condition), row.get(resolved.condition))
            else:
                label_raw = decode_class_label(features.get(resolved.label), row.get(resolved.label))
                label_text = str(label_raw)
                if "___" in label_text:
                    plant_raw, condition_raw = label_text.split("___", 1)
                else:
                    plant_raw, condition_raw = "unknown", label_text

            plant = normalize_text(plant_raw)
            condition = normalize_text(condition_raw)
            label = combined_label(plant, condition)
            source_raw = (
                decode_class_label(features.get(resolved.source), row.get(resolved.source))
                if resolved.source
                else "unknown"
            )
            source = normalize_text(source_raw)

            class_counts[(plant, condition, label)] += 1
            plant_counts[plant] += 1
            condition_counts[condition] += 1
            source_counts[source] += 1
            split_counts[split_name] += 1
            class_sources[label][source] += 1

            if args.verify_images and resolved.image:
                if not validate_image(row.get(resolved.image)):
                    corrupt_images.append({"split": split_name, "index": index, "label": label})

        write_json(args.output_dir / "dataset_schema.json", schema_report)

    class_rows = []
    for (plant, condition, label), count in sorted(
        class_counts.items(), key=lambda item: (-item[1], item[0][2])
    ):
        class_rows.append(
            {
                "label": label,
                "plant": plant,
                "condition": condition,
                "count": count,
                "source_count": len(class_sources[label]),
                "sources": json.dumps(dict(class_sources[label].most_common()), ensure_ascii=False),
            }
        )

    save_counter(
        args.output_dir / "class_counts.csv",
        ["label", "plant", "condition", "count", "source_count", "sources"],
        class_rows,
    )
    save_counter(
        args.output_dir / "plant_counts.csv",
        ["plant", "count"],
        ({"plant": key, "count": value} for key, value in plant_counts.most_common()),
    )
    save_counter(
        args.output_dir / "condition_counts.csv",
        ["condition", "count"],
        ({"condition": key, "count": value} for key, value in condition_counts.most_common()),
    )
    save_counter(
        args.output_dir / "source_counts.csv",
        ["source", "count"],
        ({"source": key, "count": value} for key, value in source_counts.most_common()),
    )

    available = {
        "dataset_id": args.dataset_id,
        "total_examples_inspected": sum(split_counts.values()),
        "split_counts": dict(split_counts),
        "plants": sorted(plant_counts),
        "conditions": sorted(condition_counts),
        "classes": [row["label"] for row in class_rows],
        "class_details": class_rows,
        "corrupt_image_count": len(corrupt_images),
    }
    write_json(args.output_dir / "available_classes.json", available)
    if args.verify_images:
        write_json(args.output_dir / "corrupt_images.json", corrupt_images)

    print(f"\nInspection complete: {sum(split_counts.values()):,} rows")
    print(f"Plants: {len(plant_counts)} | Conditions: {len(condition_counts)} | Classes: {len(class_counts)}")
    print(f"Reports written to: {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
