from pathlib import Path

from app.paths import knowledge_base_path, labels_path, model_path


def test_artifact_paths_resolve_without_using_the_working_directory(
    monkeypatch, tmp_path
) -> None:
    monkeypatch.chdir(tmp_path)
    assert model_path().is_file()
    assert labels_path().is_file()
    assert knowledge_base_path().is_file()
    assert model_path().name == "plant_disease_fp32.onnx"
    assert model_path().parent.name == "leafwise-24"
    assert Path("models/labels.json").exists() is False
