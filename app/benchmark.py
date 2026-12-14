from __future__ import annotations

import argparse
import json
import resource
import statistics
import time
from pathlib import Path

from app.inference import PlantDiseaseClassifier, Thresholds
from app.preprocessing import load_image

DEFAULT_MODEL = Path("models/plant_disease_fp32.onnx")
DEFAULT_LABELS = Path("models/labels.json")
DEFAULT_OUTPUT = Path("artifacts/local_benchmark.json")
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
    image_paths = sorted(p for p in image_dir.glob("*") if p.suffix.lower() in IMAGE_EXTENSIONS)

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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Benchmark the offline ONNX model against a directory of images.")
    parser.add_argument("image_dir", type=Path)
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    parser.add_argument("--labels", type=Path, default=DEFAULT_LABELS)
    parser.add_argument("--threads", type=int, default=None)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    report = run_benchmark(args.image_dir, model_path=args.model, labels_path=args.labels, threads=args.threads)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(json.dumps(report, indent=2))
    print(f"\nReport written to {args.output}")


if __name__ == "__main__":
    main()
