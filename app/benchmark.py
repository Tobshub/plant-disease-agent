from __future__ import annotations

import argparse
import json
import resource
import statistics
import time
from pathlib import Path

from app.inference import PlantDiseaseClassifier, Thresholds
from app.paths import benchmark_report_path, labels_path, model_path
from app.preprocessing import load_image

DEFAULT_MODEL = model_path()
DEFAULT_LABELS = labels_path()
DEFAULT_OUTPUT = benchmark_report_path()
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, round((pct / 100.0) * (len(ordered) - 1)))
    return ordered[index]


def run_benchmark(
    image_dir: str | Path,
    *,
    model_path: str | Path = DEFAULT_MODEL,
    labels_path: str | Path = DEFAULT_LABELS,
    threads: int | None = None,
) -> dict:
    image_dir = Path(image_dir)
    image_paths = sorted(
        p for p in image_dir.glob("*") if p.suffix.lower() in IMAGE_EXTENSIONS
    )

    load_started = time.perf_counter()
    classifier = PlantDiseaseClassifier(
        model_path, labels_path, thresholds=Thresholds(), intra_op_threads=threads
    )
    load_ms = (time.perf_counter() - load_started) * 1000.0

    latencies_ms: list[float] = []
    first_inference_ms: float | None = None

    for path in image_paths:
        image = load_image(path)
        result = classifier.predict(image, top_k=3)
        latencies_ms.append(result["inference_ms"])
        if first_inference_ms is None:
            first_inference_ms = result["inference_ms"]

    rss_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss

    report = {
        "images_processed": len(image_paths),
        "model_load_ms": load_ms,
        "first_inference_ms": first_inference_ms,
        "mean_latency_ms": statistics.fmean(latencies_ms) if latencies_ms else None,
        "median_latency_ms": statistics.median(latencies_ms) if latencies_ms else None,
        "p95_latency_ms": _percentile(latencies_ms, 95) if latencies_ms else None,
        "min_latency_ms": min(latencies_ms) if latencies_ms else None,
        "max_latency_ms": max(latencies_ms) if latencies_ms else None,
        "process_rss_kb": rss_kb,
        "onnxruntime_provider": classifier.session.get_providers()[0],
        "threads": threads,
    }
    return report


def compare_thread_counts(
    image_dir: str | Path,
    thread_counts: list[int],
    *,
    model_path: str | Path = DEFAULT_MODEL,
    labels_path: str | Path = DEFAULT_LABELS,
) -> dict:
    if not thread_counts:
        raise ValueError("thread_counts must contain at least one value")
    comparisons = [
        run_benchmark(
            image_dir,
            model_path=model_path,
            labels_path=labels_path,
            threads=count,
        )
        for count in thread_counts
    ]
    return {"comparisons": comparisons}


def _parse_thread_counts(value: str) -> list[int]:
    counts: list[int] = []
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        count = int(part)
        if count < 1:
            raise argparse.ArgumentTypeError("thread counts must be at least 1")
        counts.append(count)
    if not counts:
        raise argparse.ArgumentTypeError("provide at least one thread count")
    return counts


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Benchmark the offline ONNX model against a directory of images."
    )
    parser.add_argument("image_dir", type=Path)
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    parser.add_argument("--labels", type=Path, default=DEFAULT_LABELS)
    parser.add_argument(
        "--threads",
        type=int,
        default=None,
        help="Intra-op thread count. Default lets ONNX Runtime choose.",
    )
    parser.add_argument(
        "--compare-threads",
        type=_parse_thread_counts,
        default=None,
        help="Comma-separated thread counts to compare, for example 1,2,4.",
    )
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.compare_threads:
        report = compare_thread_counts(
            args.image_dir,
            args.compare_threads,
            model_path=args.model,
            labels_path=args.labels,
        )
    else:
        report = run_benchmark(
            args.image_dir,
            model_path=args.model,
            labels_path=args.labels,
            threads=args.threads,
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(json.dumps(report, indent=2))
    print(f"\nReport written to {args.output}")


if __name__ == "__main__":
    main()
