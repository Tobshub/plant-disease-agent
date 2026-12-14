"""Scaffold for a future plant-then-disease classifier.

This module is not imported by the offline application. The hackathon runtime
keeps the single 13-class FP32 ONNX model.
"""

from __future__ import annotations


def classify_plant_then_disease(image: object) -> dict[str, object]:
    """Return a plant id, then a disease id from a plant-specific model.

    Not implemented. Training or swapping this in would replace the current
    model, which this prototype does not do.
    """
    del image
    raise NotImplementedError(
        "Two-stage classification is a scaffold only. "
        "The runtime uses models/plant_disease_fp32.onnx."
    )
