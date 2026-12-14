from pathlib import Path

import pytest

from experimental.non_leaf import detect_leaf
from experimental.two_stage import classify_plant_then_disease


def test_scaffolds_are_not_wired_into_the_app() -> None:
    app_dir = Path("app")
    for path in app_dir.glob("*.py"):
        source = path.read_text(encoding="utf-8")
        assert "experimental" not in source


def test_two_stage_scaffold_is_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        classify_plant_then_disease(object())


def test_non_leaf_scaffold_is_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        detect_leaf(object())
