from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable, Mapping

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
except ModuleNotFoundError:  # Allows: python training/prepare_dataset.py
    from dataset_utils import (  # type: ignore
        combined_label,
        decode_class_label,
        normalize_text,
        resolve_columns,
        write_json,
    )

DEFAULT_DATASET_ID = "cqin/unified_plant_disease"
SPLIT_NAMES = ("train", "validation", "test")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Filter selected plant-disease classes, cap class sizes, create "
            "reproducible source-aware splits, and save a prepared Hugging Face dataset."
        )
    )
    parser.add_argument("--config-file", type=Path, default=Path("data/prepare_config.json"))
    parser.add_argument("--dataset-id", default=None)
    parser.add_argument("--dataset-config", default=None)
    parser.add_argument("--revision", default=None)
    parser.add_argument("--selected-classes-file", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/prepared_dataset"))
    parser.add_argument("--labels-file", type=Path, default=Path("models/labels.json"))
    parser.add_argument("--minimum-images-per-class", type=int, default=None)
    parser.add_argument("--maximum-images-per-class", type=int, default=None)
    parser.add_argument("--train-ratio", type=float, default=None)
    parser.add_argument("--validation-ratio", type=float, default=None)
    parser.add_argument("--test-ratio", type=float, default=None)
    parser.add_argument("--random-seed", type=int, default=None)
    parser.add_argument("--image-column", default=None)
    parser.add_argument("--plant-column", default=None)
    parser.add_argument("--condition-column", default=None)
    parser.add_argument("--source-column", default=None)
    parser.add_argument("--label-column", default=None)
    parser.add_argument(
        "--verify-images",
        action="store_true",
        help="Decode selected images and discard unreadable records. This is slower.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace an existing prepared dataset directory.",
    )
    return parser.parse_args()


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return payload


def resolve_settings(args: argparse.Namespace) -> dict[str, Any]:
    config = load_json(args.config_file) if args.config_file.exists() else {}

    def choose(name: str, cli_value: Any, default: Any) -> Any:
        return cli_value if cli_value is not None else config.get(name, default)

    selected_classes_file = choose(
        "selected_classes_file", args.selected_classes_file, "data/selected_classes.json"
    )
    settings = {
        "dataset_id": choose("dataset_name", args.dataset_id, DEFAULT_DATASET_ID),
        "dataset_config": args.dataset_config,
        "revision": args.revision,
        "selected_classes_file": Path(selected_classes_file),
        "output_dir": args.output_dir,
        "labels_file": args.labels_file,
        "minimum_images_per_class": int(
            choose("minimum_images_per_class", args.minimum_images_per_class, 500)
        ),
        "maximum_images_per_class": int(
            choose("maximum_images_per_class", args.maximum_images_per_class, 2500)
        ),
        "train_ratio": float(choose("train_ratio", args.train_ratio, 0.70)),
        "validation_ratio": float(
            choose("validation_ratio", args.validation_ratio, 0.15)
        ),
        "test_ratio": float(choose("test_ratio", args.test_ratio, 0.15)),
        "random_seed": int(choose("random_seed", args.random_seed, 42)),
        "verify_images": args.verify_images,
        "overwrite": args.overwrite,
        "column_overrides": {
            "image": args.image_column,
            "plant": args.plant_column,
            "condition": args.condition_column,
            "source": args.source_column,
            "label": args.label_column,
        },
    }
    validate_settings(settings)
    return settings


def validate_settings(settings: Mapping[str, Any]) -> None:
    minimum = settings["minimum_images_per_class"]
    maximum = settings["maximum_images_per_class"]
    if minimum < 1:
        raise ValueError("minimum_images_per_class must be at least 1")
    if maximum < minimum:
        raise ValueError("maximum_images_per_class must be >= minimum_images_per_class")

    ratios = [settings["train_ratio"], settings["validation_ratio"], settings["test_ratio"]]
    if any(ratio <= 0 for ratio in ratios):
        raise ValueError("All split ratios must be greater than zero")
    if abs(sum(ratios) - 1.0) > 1e-8:
        raise ValueError(f"Split ratios must sum to 1.0; received {sum(ratios):.6f}")


def iter_dataset_splits(dataset: Any) -> Iterable[tuple[str, Any]]:
    from datasets import Dataset, DatasetDict

    if isinstance(dataset, DatasetDict):
        yield from dataset.items()
    elif isinstance(dataset, Dataset):
        yield "train", dataset
    else:
        raise TypeError(
            "prepare_dataset requires a non-streaming Hugging Face Dataset or DatasetDict; "
            f"received {type(dataset)!r}"
        )


def merge_splits(dataset: Any) -> Any:
    from datasets import concatenate_datasets

    splits = [split for _, split in iter_dataset_splits(dataset)]
    if not splits:
        raise RuntimeError("The dataset contains no splits")
    return splits[0] if len(splits) == 1 else concatenate_datasets(splits)


def extract_metadata(
    row: Mapping[str, Any],
    features: Mapping[str, Any],
    resolved: Any,
) -> tuple[str, str, str, str]:
    if resolved.plant and resolved.condition:
        plant_raw = decode_class_label(features.get(resolved.plant), row.get(resolved.plant))
        condition_raw = decode_class_label(
            features.get(resolved.condition), row.get(resolved.condition)
        )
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
    return plant, condition, label, source


def image_is_readable(value: Any) -> bool:
    try:
        if isinstance(value, Image.Image):
            value.load()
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


def stable_record_id(original_index: int, label: str, source: str) -> str:
    raw = f"{original_index}|{label}|{source}".encode("utf-8")
    return hashlib.sha1(raw).hexdigest()[:16]


def allocate_counts(total: int, ratios: tuple[float, float, float]) -> dict[str, int]:
    """Allocate an integer total while preserving ratios and all records."""
    raw = [total * ratio for ratio in ratios]
    counts = [int(value) for value in raw]
    remaining = total - sum(counts)
    remainders = sorted(
        range(len(raw)), key=lambda index: (raw[index] - counts[index], -index), reverse=True
    )
    for index in remainders[:remaining]:
        counts[index] += 1
    return dict(zip(SPLIT_NAMES, counts, strict=True))


def source_aware_split(
    records: list[dict[str, Any]],
    ratios: tuple[float, float, float],
    seed: int,
) -> dict[str, list[dict[str, Any]]]:
    """Split each class/source group independently for source representation."""
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        grouped[(record["label_name"], record["source_name"])].append(record)

    output = {name: [] for name in SPLIT_NAMES}
    for group_key in sorted(grouped):
        group = grouped[group_key]
        group_seed = seed + int(hashlib.sha1("|".join(group_key).encode()).hexdigest()[:8], 16)
        random.Random(group_seed).shuffle(group)
        allocation = allocate_counts(len(group), ratios)
        cursor = 0
        for split_name in SPLIT_NAMES:
            end = cursor + allocation[split_name]
            output[split_name].extend(group[cursor:end])
            cursor = end

    for offset, split_name in enumerate(SPLIT_NAMES):
        random.Random(seed + offset).shuffle(output[split_name])
    return output


def write_manifest(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "record_id",
        "original_index",
        "label_id",
        "label_name",
        "plant",
        "condition",
        "source_name",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows({key: record[key] for key in fieldnames} for record in records)


def build_summary(
    split_records: Mapping[str, list[dict[str, Any]]],
    selected_before_cap: Counter[str],
    selected_after_cap: Counter[str],
    corrupt_count: int,
    settings: Mapping[str, Any],
) -> dict[str, Any]:
    split_summary: dict[str, Any] = {}
    for split_name, records in split_records.items():
        class_counts = Counter(record["label_name"] for record in records)
        source_counts = Counter(record["source_name"] for record in records)
        split_summary[split_name] = {
            "total": len(records),
            "class_counts": dict(sorted(class_counts.items())),
            "source_counts": dict(sorted(source_counts.items())),
        }

    return {
        "dataset_id": settings["dataset_id"],
        "random_seed": settings["random_seed"],
        "split_ratios": {
            "train": settings["train_ratio"],
            "validation": settings["validation_ratio"],
            "test": settings["test_ratio"],
        },
        "minimum_images_per_class": settings["minimum_images_per_class"],
        "maximum_images_per_class": settings["maximum_images_per_class"],
        "selected_counts_before_cap": dict(sorted(selected_before_cap.items())),
        "selected_counts_after_cap": dict(sorted(selected_after_cap.items())),
        "discarded_corrupt_images": corrupt_count,
        "splits": split_summary,
    }


def main() -> None:
    args = parse_args()
    settings = resolve_settings(args)

    selected_config = load_json(settings["selected_classes_file"])
    selected_classes = selected_config.get("selected_classes")
    if not isinstance(selected_classes, list) or not selected_classes:
        raise ValueError(
            f"{settings['selected_classes_file']} must contain a non-empty selected_classes array"
        )
    selected_classes = [normalize_text_part for normalize_text_part in selected_classes]
    if len(selected_classes) != len(set(selected_classes)):
        raise ValueError("selected_classes contains duplicate labels")
    selected_set = set(selected_classes)

    output_dir: Path = settings["output_dir"]
    dataset_disk_dir = output_dir / "dataset"
    if dataset_disk_dir.exists() and not settings["overwrite"]:
        raise FileExistsError(
            f"Prepared dataset already exists at {dataset_disk_dir}. "
            "Use --overwrite to replace it."
        )
    if dataset_disk_dir.exists():
        import shutil

        shutil.rmtree(dataset_disk_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Loading dataset: {settings['dataset_id']}")
    from datasets import DatasetDict, load_dataset

    dataset = load_dataset(
        settings["dataset_id"],
        settings["dataset_config"],
        revision=settings["revision"],
    )
    merged = merge_splits(dataset)
    columns = list(merged.column_names)
    resolved = resolve_columns(columns, settings["column_overrides"])
    if not resolved.image:
        raise RuntimeError(
            "Could not identify the image column. Rerun with --image-column COLUMN_NAME."
        )
    if not resolved.plant and not resolved.label:
        raise RuntimeError("Could not identify a plant or combined label column")
    if not resolved.condition and not resolved.label:
        raise RuntimeError("Could not identify a condition or combined label column")

    features = merged.features
    candidates: dict[str, list[dict[str, Any]]] = defaultdict(list)
    corrupt_count = 0

    for index, row in enumerate(tqdm(merged, desc="Filtering selected classes", unit=" rows")):
        plant, condition, label, source = extract_metadata(row, features, resolved)
        if label not in selected_set:
            continue
        if settings["verify_images"] and not image_is_readable(row.get(resolved.image)):
            corrupt_count += 1
            continue
        candidates[label].append(
            {
                "original_index": index,
                "record_id": stable_record_id(index, label, source),
                "label_name": label,
                "plant": plant,
                "condition": condition,
                "source_name": source,
            }
        )

    before_cap = Counter({label: len(candidates.get(label, [])) for label in selected_classes})
    missing = [label for label, count in before_cap.items() if count == 0]
    below_minimum = [
        label
        for label, count in before_cap.items()
        if 0 < count < settings["minimum_images_per_class"]
    ]
    if missing or below_minimum:
        details = []
        if missing:
            details.append(f"missing classes: {missing}")
        if below_minimum:
            details.append(
                "classes below minimum: "
                + str({label: before_cap[label] for label in below_minimum})
            )
        raise RuntimeError("Cannot prepare dataset; " + "; ".join(details))

    sampled_records: list[dict[str, Any]] = []
    for label_id, label in enumerate(selected_classes):
        class_records = candidates[label]
        random.Random(settings["random_seed"] + label_id).shuffle(class_records)
        class_records = class_records[: settings["maximum_images_per_class"]]
        for record in class_records:
            record["label_id"] = label_id
        sampled_records.extend(class_records)

    after_cap = Counter(record["label_name"] for record in sampled_records)
    ratios = (
        settings["train_ratio"],
        settings["validation_ratio"],
        settings["test_ratio"],
    )
    split_records = source_aware_split(sampled_records, ratios, settings["random_seed"])

    prepared_splits: dict[str, Any] = {}
    for split_name, records in split_records.items():
        indices = [record["original_index"] for record in records]
        split_dataset = merged.select(indices)
        split_dataset = split_dataset.add_column(
            "label_name", [record["label_name"] for record in records]
        )
        split_dataset = split_dataset.add_column(
            "label_id", [record["label_id"] for record in records]
        )
        split_dataset = split_dataset.add_column(
            "plant_name", [record["plant"] for record in records]
        )
        split_dataset = split_dataset.add_column(
            "condition_name", [record["condition"] for record in records]
        )
        split_dataset = split_dataset.add_column(
            "source_name", [record["source_name"] for record in records]
        )
        split_dataset = split_dataset.add_column(
            "record_id", [record["record_id"] for record in records]
        )
        prepared_splits[split_name] = split_dataset
        write_manifest(output_dir / "manifests" / f"{split_name}.csv", records)

    prepared = DatasetDict(prepared_splits)
    prepared.save_to_disk(str(dataset_disk_dir))

    labels_payload = {
        "id_to_label": {str(index): label for index, label in enumerate(selected_classes)},
        "label_to_id": {label: index for index, label in enumerate(selected_classes)},
        "classes": selected_classes,
    }
    write_json(settings["labels_file"], labels_payload)
    write_json(output_dir / "labels.json", labels_payload)

    summary = build_summary(
        split_records,
        before_cap,
        after_cap,
        corrupt_count,
        settings,
    )
    summary["resolved_columns"] = resolved.to_dict()
    write_json(output_dir / "summary.json", summary)

    print("\nDataset preparation complete")
    print(f"Classes: {len(selected_classes)}")
    print(f"Selected before cap: {sum(before_cap.values()):,}")
    print(f"Selected after cap: {sum(after_cap.values()):,}")
    for split_name in SPLIT_NAMES:
        print(f"{split_name.title()}: {len(split_records[split_name]):,}")
    print(f"Prepared dataset: {dataset_disk_dir.resolve()}")
    print(f"Labels: {settings['labels_file'].resolve()}")
    print(f"Summary: {(output_dir / 'summary.json').resolve()}")


if __name__ == "__main__":
    main()

