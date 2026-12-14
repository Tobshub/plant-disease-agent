import json

from PIL import Image

from app.benchmark import compare_thread_counts, run_benchmark


def test_benchmark_report_includes_latency_and_provider(tmp_path) -> None:
    Image.new("RGB", (96, 96), (30, 140, 50)).save(tmp_path / "leaf.png")
    report = run_benchmark(tmp_path, threads=1)

    assert report["images_processed"] == 1
    assert report["threads"] == 1
    assert report["onnxruntime_provider"] == "CPUExecutionProvider"
    assert report["model_load_ms"] > 0
    assert report["first_inference_ms"] > 0
    assert report["mean_latency_ms"] > 0
    assert report["median_latency_ms"] > 0
    assert report["p95_latency_ms"] > 0
    assert report["min_latency_ms"] <= report["max_latency_ms"]
    assert report["process_rss_kb"] > 0


def test_benchmark_can_compare_thread_counts(tmp_path) -> None:
    Image.new("RGB", (96, 96), (30, 140, 50)).save(tmp_path / "leaf.png")
    report = compare_thread_counts(tmp_path, [1, 2])
    assert [item["threads"] for item in report["comparisons"]] == [1, 2]
    assert all(item["images_processed"] == 1 for item in report["comparisons"])


def test_benchmark_writes_json_report(tmp_path, monkeypatch) -> None:
    Image.new("RGB", (64, 64), (20, 80, 20)).save(tmp_path / "leaf.jpg")
    output = tmp_path / "report.json"
    monkeypatch.setattr(
        "sys.argv",
        ["app.benchmark", str(tmp_path), "--threads", "1", "--output", str(output)],
    )
    from app.benchmark import main

    main()
    saved = json.loads(output.read_text(encoding="utf-8"))
    assert saved["threads"] == 1
    assert saved["images_processed"] == 1
