from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import numpy as np
from PIL import Image

if TYPE_CHECKING:
    from app.preprocessing import ImageInput

MIN_WIDTH = 64
MIN_HEIGHT = 64
BLUR_VARIANCE_MIN = 40.0
DARK_MEAN_MAX = 25.0
DARK_PIXEL_RATIO_MAX = 0.85
# 215 stays above the brightest licensed original (a paper page near 201)
# and catches washed-out 2.4x exposures that land around 220–230.
BRIGHT_MEAN_MIN = 215.0
BRIGHT_PIXEL_RATIO_MAX = 0.85
CONTRAST_STD_MIN = 12.0
# Soil, paper, skin, and fruit sit near 0. Real leaves in the licensed set
# are about 0.09 (a sky-heavy mosaic photo) and up. 0.05 leaves that mosaic
# photo eligible and rejects frames that are barely green at all.
GREEN_LEAF_FRACTION_MIN = 0.05

_LAPLACIAN_KERNEL = np.array(
    [[0, 1, 0], [1, -4, 1], [0, 1, 0]],
    dtype=np.float32,
)


@dataclass
class ImageQualityResult:
    accepted: bool
    reasons: list[str] = field(default_factory=list)
    metrics: dict[str, float] = field(default_factory=dict)


def _variance_of_laplacian(gray: np.ndarray) -> float:
    padded = np.pad(gray, 1, mode="edge")
    convolved = (
        padded[0:-2, 1:-1] * _LAPLACIAN_KERNEL[0, 1]
        + padded[2:, 1:-1] * _LAPLACIAN_KERNEL[2, 1]
        + padded[1:-1, 0:-2] * _LAPLACIAN_KERNEL[1, 0]
        + padded[1:-1, 2:] * _LAPLACIAN_KERNEL[1, 2]
        + gray * _LAPLACIAN_KERNEL[1, 1]
    )
    return float(convolved.var())


def green_leaf_fraction(image: Image.Image) -> float:
    """Share of pixels that are clearly greener than they are red or blue."""
    array = np.asarray(image.convert("RGB"), dtype=np.float32) / 255.0
    red, green, blue = array[:, :, 0], array[:, :, 1], array[:, :, 2]
    leaf = (green > red + 0.04) & (green > blue + 0.02) & (green > 0.12)
    return float(leaf.mean())


def assess_image_quality(
    image: Image.Image,
    *,
    min_width: int = MIN_WIDTH,
    min_height: int = MIN_HEIGHT,
    blur_variance_min: float = BLUR_VARIANCE_MIN,
    dark_mean_max: float = DARK_MEAN_MAX,
    dark_pixel_ratio_max: float = DARK_PIXEL_RATIO_MAX,
    bright_mean_min: float = BRIGHT_MEAN_MIN,
    bright_pixel_ratio_max: float = BRIGHT_PIXEL_RATIO_MAX,
    contrast_std_min: float = CONTRAST_STD_MIN,
) -> ImageQualityResult:
    width, height = image.size
    gray = np.asarray(image.convert("L"), dtype=np.float32)
    leaf_fraction = green_leaf_fraction(image)

    mean_brightness = float(gray.mean())
    std_brightness = float(gray.std())
    dark_pixel_ratio = float((gray < 40).mean())
    bright_pixel_ratio = float((gray > 215).mean())
    blur_variance = _variance_of_laplacian(gray)

    metrics = {
        "width": float(width),
        "height": float(height),
        "mean_brightness": mean_brightness,
        "std_brightness": std_brightness,
        "dark_pixel_ratio": dark_pixel_ratio,
        "bright_pixel_ratio": bright_pixel_ratio,
        "blur_variance": blur_variance,
        "green_leaf_fraction": leaf_fraction,
    }

    reasons: list[str] = []

    if width < min_width or height < min_height:
        reasons.append(
            f"Image is too small ({width}x{height}px). Use at least {min_width}x{min_height}px."
        )

    if mean_brightness <= dark_mean_max or dark_pixel_ratio >= dark_pixel_ratio_max:
        reasons.append(
            "Image is almost completely dark. Retake the photo in better light."
        )

    if (
        mean_brightness >= bright_mean_min
        or bright_pixel_ratio >= bright_pixel_ratio_max
    ):
        reasons.append(
            "Image is almost completely bright/washed out. Reduce glare or exposure."
        )

    if std_brightness < contrast_std_min:
        reasons.append(
            "Image has very low contrast. Retake with clearer lighting on the leaf."
        )

    if blur_variance < blur_variance_min:
        reasons.append(
            "Image appears too blurry. Hold the camera steady and focus on the leaf."
        )

    if leaf_fraction < GREEN_LEAF_FRACTION_MIN:
        reasons.append(
            "Very little of this photo looks like a green leaf. "
            "Photograph a cassava, corn, pepper, or tomato leaf."
        )

    return ImageQualityResult(accepted=not reasons, reasons=reasons, metrics=metrics)


def screen_image(image: ImageInput) -> tuple[Image.Image, ImageQualityResult]:
    """Load an image and assess quality before any model inference."""
    from app.preprocessing import load_image

    loaded = load_image(image)
    return loaded, assess_image_quality(loaded)
