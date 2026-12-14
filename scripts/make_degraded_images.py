"""Build reproducible blur, exposure, contrast, and size variants.

Run from the repository root after the licensed originals exist:

    python -m scripts.make_degraded_images

The same inputs always produce the same files. No random noise is added.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ORIGINALS = ROOT / "data" / "test_images" / "licensed" / "originals"
DEGRADED = ROOT / "data" / "test_images" / "licensed" / "degraded"
JPEG_QUALITY = 75


def gaussian_blur(image: Image.Image, radius: float) -> Image.Image:
    return image.filter(ImageFilter.GaussianBlur(radius=radius))


def motion_blur(image: Image.Image, length: int) -> Image.Image:
    if length < 1 or length % 2 == 0:
        raise ValueError("motion blur length must be a positive odd integer")
    array = np.asarray(image.convert("RGB"), dtype=np.float32)
    kernel = np.ones(length, dtype=np.float32) / float(length)
    padded = np.pad(array, ((0, 0), (length // 2, length // 2), (0, 0)), mode="edge")
    blurred = np.zeros_like(array)
    for offset in range(length):
        blurred += padded[:, offset : offset + array.shape[1], :] * kernel[offset]
    return Image.fromarray(np.clip(np.rint(blurred), 0, 255).astype(np.uint8))


def darken(image: Image.Image, factor: float) -> Image.Image:
    array = np.asarray(image.convert("RGB"), dtype=np.float32) * float(factor)
    return Image.fromarray(np.clip(np.rint(array), 0, 255).astype(np.uint8))


def overexpose(image: Image.Image, gain: float) -> Image.Image:
    array = np.asarray(image.convert("RGB"), dtype=np.float32) * float(gain)
    return Image.fromarray(np.clip(np.rint(array), 0, 255).astype(np.uint8))


def low_contrast(image: Image.Image, factor: float = 0.12) -> Image.Image:
    array = np.asarray(image.convert("RGB"), dtype=np.float32)
    mean = array.mean(axis=(0, 1), keepdims=True)
    flattened = mean + (array - mean) * float(factor)
    return Image.fromarray(np.clip(np.rint(flattened), 0, 255).astype(np.uint8))


def tiny(image: Image.Image, size: int = 40) -> Image.Image:
    return image.convert("RGB").resize((size, size), Image.Resampling.BOX)


VARIANTS: list[tuple[str, object]] = [
    ("gauss_r3", lambda image: gaussian_blur(image, 3)),
    ("gauss_r8", lambda image: gaussian_blur(image, 8)),
    ("gauss_r16", lambda image: gaussian_blur(image, 16)),
    ("motion_15", lambda image: motion_blur(image, 15)),
    ("motion_35", lambda image: motion_blur(image, 35)),
    ("dark_0.45", lambda image: darken(image, 0.45)),
    ("dark_0.18", lambda image: darken(image, 0.18)),
    ("over_2.4", lambda image: overexpose(image, 2.4)),
    ("low_contrast", lambda image: low_contrast(image, 0.12)),
    ("tiny_40", lambda image: tiny(image, 40)),
]


def build_variants(
    originals_dir: Path = ORIGINALS, output_dir: Path = DEGRADED
) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    sources = sorted(originals_dir.glob("*.jpg"))
    if not sources:
        raise FileNotFoundError(f"No originals in {originals_dir}")
    for source in sources:
        image = Image.open(source).convert("RGB")
        for name, transform in VARIANTS:
            destination = output_dir / f"{source.stem}__{name}.jpg"
            variant = transform(image)
            variant.save(
                destination, format="JPEG", quality=JPEG_QUALITY, optimize=True
            )
            written.append(destination)
    return written


def main() -> None:
    written = build_variants()
    print(f"Wrote {len(written)} degraded images to {DEGRADED}")


if __name__ == "__main__":
    main()
