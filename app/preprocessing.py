from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import BinaryIO, Union

import numpy as np
from PIL import Image, UnidentifiedImageError

IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)
ImageInput = Union[str, Path, bytes, bytearray, BinaryIO, Image.Image]


def load_image(image: ImageInput) -> Image.Image:
    try:
        if isinstance(image, Image.Image):
            loaded = image.copy()
        elif isinstance(image, (str, Path)):
            loaded = Image.open(image)
        elif isinstance(image, (bytes, bytearray)):
            loaded = Image.open(BytesIO(image))
        elif hasattr(image, "read"):
            loaded = Image.open(image)
        else:
            raise TypeError(f"Unsupported image input type: {type(image)!r}")
        loaded.load()
        return loaded.convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("The supplied file is not a readable image.") from exc


def preprocess_image(image: ImageInput, image_size: int = 224) -> np.ndarray:
    if image_size < 32:
        raise ValueError("image_size must be at least 32")

    loaded = load_image(image)
    resized = loaded.resize((image_size, image_size), Image.Resampling.BILINEAR)
    array = np.asarray(resized, dtype=np.float32) / 255.0
    array = (array - IMAGENET_MEAN) / IMAGENET_STD
    array = np.transpose(array, (2, 0, 1))
    return np.expand_dims(array, axis=0).astype(np.float32, copy=False)
