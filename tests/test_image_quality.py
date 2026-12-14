from __future__ import annotations

import numpy as np
import pytest
from PIL import Image

from app.image_quality import assess_image_quality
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


def test_corrupt_image_bytes_raise_via_preprocessing_loader() -> None:
    with pytest.raises(ValueError):
        load_image(b"not an image")
