import json
import sys

import pytest
from PIL import Image

from app.inference import PlantDiseaseClassifier


def test_cli_rejects_dark_image_before_inference(monkeypatch, tmp_path, capsys) -> None:
    image_path = tmp_path / "dark.png"
    Image.new("RGB", (90, 90), (0, 0, 0)).save(image_path)
    calls: list[object] = []
    monkeypatch.setattr(
        PlantDiseaseClassifier, "predict", lambda *_args, **_kwargs: calls.append(1)
    )
    monkeypatch.setattr(sys, "argv", ["app.inference", str(image_path)])

    from app.inference import main

    main()

    assert calls == []
    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "quality_rejected"
    assert payload["reasons"]
    assert "dark" in payload["reasons"][0].lower()


def test_cli_fatal_error_exits_nonzero_without_a_traceback(
    monkeypatch, tmp_path, capsys
) -> None:
    image_path = tmp_path / "leaf.png"
    Image.new("RGB", (90, 90), (40, 120, 40)).save(image_path)
    monkeypatch.setattr(
        sys,
        "argv",
        ["app.inference", str(image_path), "--model", str(tmp_path / "missing.onnx")],
    )

    from app.inference import main

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 1
    captured = capsys.readouterr()
    assert "ONNX model not found" in captured.err
    assert "Traceback" not in captured.err
    assert captured.out == ""


def test_cli_corrupt_image_exits_nonzero(monkeypatch, tmp_path, capsys) -> None:
    bad = tmp_path / "bad.png"
    bad.write_bytes(b"not an image")
    monkeypatch.setattr(sys, "argv", ["app.inference", str(bad)])

    from app.inference import main

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 1
    assert "not a readable image" in capsys.readouterr().err
