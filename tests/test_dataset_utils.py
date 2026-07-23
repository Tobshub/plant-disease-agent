from training.dataset_utils import combined_label, normalize_text, resolve_columns


def test_normalize_text():
    assert normalize_text(" Tomato - Early Blight ") == "tomato_early_blight"


def test_combined_label():
    assert combined_label("Cassava", "Mosaic Disease") == "cassava___mosaic_disease"


def test_resolve_common_columns():
    resolved = resolve_columns(["image", "plant", "state", "source"])
    assert resolved.image == "image"
    assert resolved.plant == "plant"
    assert resolved.condition == "state"
    assert resolved.source == "source"
