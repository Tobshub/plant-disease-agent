from argparse import Namespace
from pathlib import Path

import pytest

import app.main as app_main
from app.paths import labels_path, model_path


def _args(model: Path) -> Namespace:
    return Namespace(
        model=model,
        labels=labels_path(),
        knowledge_base=Path("data/disease_info.json"),
        minimum_confidence=0.65,
        minimum_margin=0.15,
        threads=None,
        port=7860,
        open_browser=False,
        no_logging=True,
    )


def test_startup_validation_fails_before_launch(monkeypatch, tmp_path, capsys) -> None:
    launched: list[object] = []
    monkeypatch.setattr(
        app_main, "parse_args", lambda: _args(tmp_path / "missing.onnx")
    )
    monkeypatch.setattr(
        app_main.gr.Blocks, "launch", lambda *_args, **_kwargs: launched.append(1)
    )

    with pytest.raises(SystemExit) as exc:
        app_main.main()

    assert exc.value.code == 1
    assert launched == []
    assert "Startup validation failed" in capsys.readouterr().err
    assert "Traceback" not in capsys.readouterr().err


def test_startup_validation_rejects_bad_thresholds(monkeypatch, capsys) -> None:
    args = _args(model_path())
    args.minimum_confidence = 2
    monkeypatch.setattr(app_main, "parse_args", lambda: args)

    with pytest.raises(SystemExit) as exc:
        app_main.main()

    assert exc.value.code == 1
    assert "minimum_confidence" in capsys.readouterr().err


def test_gradio_analytics_are_disabled_on_import() -> None:
    import os

    assert os.environ["GRADIO_ANALYTICS_ENABLED"] == "False"
    assert os.environ["HF_HUB_DISABLE_TELEMETRY"] == "1"
