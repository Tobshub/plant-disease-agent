from __future__ import annotations

import numpy as np
import pytest
from PIL import Image

from app.image_quality import assess_image_quality, green_leaf_fraction
from app.preprocessing import load_image

RNG = np.random.default_rng(0)


def _image_from_array(array: np.ndarray) -> Image.Image:
    return Image.fromarray(array.astype(np.uint8))


def test_clear_image_is_accepted() -> None:
    noise = RNG.integers(80, 180, size=(200, 200, 3), dtype=np.uint8)
    result = assess_image_quality(_image_from_array(noise))
    assert result.accepted
    assert result.reasons == []


def test_tiny_image_is_rejected() -> None:
    noise = RNG.integers(80, 180, size=(20, 20, 3), dtype=np.uint8)
    result = assess_image_quality(_image_from_array(noise))
    assert not result.accepted
    assert any("too small" in reason for reason in result.reasons)


def test_blurry_image_is_rejected() -> None:
    gradient = np.tile(np.linspace(60, 200, 200).astype(np.uint8), (200, 1))
    gradient_rgb = np.stack([gradient] * 3, axis=-1)
    result = assess_image_quality(_image_from_array(gradient_rgb))
    assert not result.accepted
    assert any("blurry" in reason for reason in result.reasons)


def test_near_black_image_is_rejected() -> None:
    dark = Image.new("RGB", (200, 200), (5, 5, 5))
    result = assess_image_quality(dark)
    assert not result.accepted
    assert any("dark" in reason for reason in result.reasons)


def test_near_white_image_is_rejected() -> None:
    bright = Image.new("RGB", (200, 200), (250, 250, 250))
    result = assess_image_quality(bright)
    assert not result.accepted
    assert any("bright" in reason for reason in result.reasons)


def test_low_contrast_image_is_rejected() -> None:
    noise = RNG.integers(-3, 3, size=(200, 200, 3))
    flat = np.clip(128 + noise, 0, 255)
    result = assess_image_quality(_image_from_array(flat))
    assert not result.accepted
    assert any("contrast" in reason for reason in result.reasons)


def test_reasons_are_human_readable_strings() -> None:
    dark = Image.new("RGB", (200, 200), (5, 5, 5))
    result = assess_image_quality(dark)
    assert all(isinstance(reason, str) and reason for reason in result.reasons)


def test_metrics_contains_expected_keys() -> None:
    noise = RNG.integers(80, 180, size=(200, 200, 3), dtype=np.uint8)
    result = assess_image_quality(_image_from_array(noise))
    expected_keys = {
        "width",
        "height",
        "mean_brightness",
        "std_brightness",
        "dark_pixel_ratio",
        "bright_pixel_ratio",
        "blur_variance",
    }
    assert expected_keys.issubset(result.metrics.keys())


def test_green_leaf_passes_and_skin_tone_is_rejected() -> None:
    rng = np.random.default_rng(1)
    noise = rng.integers(-70, 70, size=(180, 180, 3))
    base = np.zeros((180, 180, 3), dtype=np.int16)
    base[:] = (50, 150, 55)
    leaf = Image.fromarray(np.clip(base + noise, 0, 255).astype(np.uint8))
    skin = Image.new("RGB", (180, 180), (190, 150, 130))
    assert green_leaf_fraction(leaf) > 0.8
    assert green_leaf_fraction(skin) == 0.0
    leaf_result = assess_image_quality(leaf)
    assert leaf_result.accepted, leaf_result.reasons
    skin_result = assess_image_quality(skin)
    assert not skin_result.accepted
    assert any("green leaf" in reason for reason in skin_result.reasons)


def test_washed_out_but_not_white_image_is_rejected() -> None:
    washed = Image.new("RGB", (180, 180), (220, 220, 220))
    result = assess_image_quality(washed)
    assert not result.accepted
    assert any("bright" in reason for reason in result.reasons)


def test_licensed_close_up_corn_leaf_is_not_rejected() -> None:
    image = load_image("data/test_images/licensed/originals/corn_healthy.jpg")
    result = assess_image_quality(image)
    assert result.accepted, result.reasons


def test_bundled_synthetic_fixtures_match_their_quality_names() -> None:
    from app.paths import test_images_dir

    root = test_images_dir()
    assert assess_image_quality(load_image(root / "clear.png")).accepted
    for name in ("blurry.png", "dark.png", "bright.png", "tiny.png"):
        result = assess_image_quality(load_image(root / name))
        assert not result.accepted, name


def test_corrupt_image_bytes_raise_via_preprocessing_loader() -> None:
    with pytest.raises(ValueError, match="not a readable image"):
        load_image(b"not an image")


@pytest.mark.parametrize("format_name", ["PNG", "JPEG", "WEBP"])
def test_common_image_formats_load(format_name: str) -> None:
    from io import BytesIO

    image = Image.new("RGB", (80, 80), (30, 90, 40))
    buffer = BytesIO()
    image.save(buffer, format=format_name)
    loaded = load_image(buffer.getvalue())
    assert loaded.size == (80, 80)
    assert loaded.mode == "RGB"


def test_large_image_preprocesses_to_model_input() -> None:
    from app.preprocessing import preprocess_image

    image = Image.new("RGB", (1600, 1200), (40, 120, 30))
    tensor = preprocess_image(image, 224)
    assert tensor.shape == (1, 3, 224, 224)
