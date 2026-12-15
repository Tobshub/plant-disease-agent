"""The app runs models/leafwise-24; the original 13-class model stays unchanged."""

from __future__ import annotations

import hashlib
import json

from app.knowledge_base import KnowledgeBase
from app.paths import (
    knowledge_base_path,
    labels_path,
    model_path,
    reference_labels_path,
    reference_model_path,
)

REFERENCE_MODEL_SHA256 = "00a43ff0d3ab5d4f198987d8e2ad4dd9dbed4610df73d1ee8085429937665a5b"
REFERENCE_LABELS_SHA256 = "e6b54859d5fe7b547f9780fb85a45db4f37c134cc364e2a5444dd0f05a2b914e"


def _sha256(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _classes(path) -> list[str]:
    return json.loads(path.read_text(encoding="utf-8"))["classes"]


def test_reference_model_and_labels_are_unchanged() -> None:
    assert _sha256(reference_model_path()) == REFERENCE_MODEL_SHA256
    assert _sha256(reference_labels_path()) == REFERENCE_LABELS_SHA256


def test_app_model_is_the_24_class_model() -> None:
    assert model_path() != reference_model_path()
    assert labels_path() != reference_labels_path()
    assert len(_classes(labels_path())) == 24


def test_original_classes_keep_their_order() -> None:
    assert _classes(labels_path())[:13] == _classes(reference_labels_path())


def test_labels_file_mappings_agree() -> None:
    payload = json.loads(labels_path().read_text(encoding="utf-8"))
    classes = payload["classes"]
    assert payload["id_to_label"] == {str(i): c for i, c in enumerate(classes)}
    assert payload["label_to_id"] == {c: i for i, c in enumerate(classes)}


def test_new_classes_have_complete_guidance() -> None:
    kb = KnowledgeBase(knowledge_base_path(), expected_labels=_classes(labels_path()))
    for label in _classes(labels_path())[13:]:
        entry = kb.get(label)
        assert entry["plant"] in {"Tomato", "Potato"}
        assert entry["summary"] != "No reviewed offline guidance is available for this model label."
