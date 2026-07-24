from __future__ import annotations

import numpy as np
from PIL import Image

from app.inference import Thresholds, softmax, split_label
from app.preprocessing import preprocess_image


def test_preprocess_image_shape_and_dtype() -> None:
    image = Image.new("RGB", (100, 80), color=(20, 40, 60))
    tensor = preprocess_image(image, 224)
    assert tensor.shape == (1, 3, 224, 224)
    assert tensor.dtype == np.float32


def test_softmax_sums_to_one() -> None:
    probabilities = softmax(np.array([[1.0, 2.0, 3.0]], dtype=np.float32))
    assert np.allclose(probabilities.sum(axis=1), 1.0)
    assert probabilities.argmax(axis=1).item() == 2


def test_split_label() -> None:
    assert split_label("tomato___late_blight") == ("Tomato", "Late Blight")


def test_threshold_validation() -> None:
    Thresholds(0.65, 0.15).validate()
