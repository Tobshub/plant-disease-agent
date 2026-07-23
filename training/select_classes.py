from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path
from typing import Any

try:
    from training.dataset_utils import write_json
except ModuleNotFoundError:
    from dataset_utils import write_json  # type: ignore


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Select a balanced prototype class subset from class_counts.csv")
    parser.add_argument("--class-counts", type=Path, default=Path("artifacts/inspection/class_counts.csv"))
    parser.add_argument("--output", type=Path, default=Path("data/selected_classes.json"))
    parser.add_argument("--plants", nargs="+", required=True, help="Normalized plant names from plant_counts.csv")
    parser.add_argument("--min-images", type=int, default=500)
    parser.add_argument("--max-conditions-per-plant", type=int, default=5)
    parser.add_argument("--target-class-count", type=int, default=20)
    parser.add_argument("--require-healthy", action=argparse.BooleanOptionalAction, default=True)
    return parser.parse_args()


def is_healthy(condition: str) -> bool:
    return condition in {"healthy", "normal", "no_disease"} or "healthy" in condition


def main() -> None:
    args = parse_args()
    plants = set(args.plants)
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)

    with args.class_counts.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            row["count"] = int(row["count"])
            row["source_count"] = int(row["source_count"])
            if row["plant"] in plants and row["count"] >= args.min_images:
                grouped[row["plant"]].append(row)

    selected: list[dict[str, Any]] = []
    warnings: list[str] = []
    for plant in args.plants:
        candidates = sorted(
            grouped.get(plant, []),
            key=lambda row: (not is_healthy(row["condition"]), -row["source_count"], -row["count"]),
        )
        if args.require_healthy and not any(is_healthy(row["condition"]) for row in candidates):
            warnings.append(f"{plant}: no healthy class met the minimum image threshold")
        selected.extend(candidates[: args.max_conditions_per_plant])

    selected = sorted(
        selected,
        key=lambda row: (-row["source_count"], -row["count"], row["label"]),
    )[: args.target_class_count]

    payload = {
        "selection_rules": {
            "plants": args.plants,
            "min_images": args.min_images,
            "max_conditions_per_plant": args.max_conditions_per_plant,
            "target_class_count": args.target_class_count,
            "require_healthy": args.require_healthy,
        },
        "warnings": warnings,
        "selected_plants": sorted({row["plant"] for row in selected}),
        "selected_classes": [row["label"] for row in selected],
        "class_details": selected,
    }
    write_json(args.output, payload)
    print(f"Selected {len(selected)} classes across {len(payload['selected_plants'])} plants")
    for warning in warnings:
        print(f"WARNING: {warning}")
    print(f"Wrote {args.output.resolve()}")


if __name__ == "__main__":
    main()
