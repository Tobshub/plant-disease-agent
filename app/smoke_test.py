from __future__ import annotations

import sys

from app.inference import PlantDiseaseClassifier
from app.knowledge_base import KnowledgeBase
from app.paths import (
    knowledge_base_path,
    labels_path,
    model_path,
)
from app.paths import test_images_dir as bundled_test_images_dir
from app.preprocessing import load_image

MODEL_PATH = model_path()
LABELS_PATH = labels_path()
KNOWLEDGE_BASE_PATH = knowledge_base_path()
TEST_IMAGES_DIR = bundled_test_images_dir()
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
EXPECTED_CLASS_COUNT = 24
EXPECTED_INPUT_SHAPE = [1, 3, 224, 224]


def run_smoke_test() -> None:
    if not MODEL_PATH.exists():
        raise RuntimeError(f"ONNX model not found: {MODEL_PATH}")
    if not LABELS_PATH.exists():
        raise RuntimeError(f"Labels file not found: {LABELS_PATH}")
    if not KNOWLEDGE_BASE_PATH.exists():
        raise RuntimeError(f"Knowledge-base file not found: {KNOWLEDGE_BASE_PATH}")

    classifier = PlantDiseaseClassifier(MODEL_PATH, LABELS_PATH)

    if len(classifier.classes) != EXPECTED_CLASS_COUNT:
        raise RuntimeError(
            f"Expected {EXPECTED_CLASS_COUNT} classes, found {len(classifier.classes)}"
        )

    knowledge_base = KnowledgeBase(
        KNOWLEDGE_BASE_PATH, expected_labels=classifier.classes
    )
    if len(knowledge_base) != EXPECTED_CLASS_COUNT:
        raise RuntimeError("Knowledge base does not cover all model classes")

    output_shape = classifier.session.get_outputs()[0].shape
    if output_shape[-1] not in (None, EXPECTED_CLASS_COUNT):
        raise RuntimeError(
            f"Model output has {output_shape[-1]} classes, expected {EXPECTED_CLASS_COUNT}"
        )

    input_shape = list(classifier.session.get_inputs()[0].shape)
    if input_shape != EXPECTED_INPUT_SHAPE:
        raise RuntimeError(
            f"Model input shape is {input_shape}, expected {EXPECTED_INPUT_SHAPE}"
        )

    preferred = TEST_IMAGES_DIR / "clear.png"
    if preferred.exists():
        image_path = preferred
    else:
        candidates = []
        if TEST_IMAGES_DIR.exists():
            candidates = sorted(
                path
                for path in TEST_IMAGES_DIR.iterdir()
                if path.suffix.lower() in IMAGE_EXTENSIONS
            )
        if not candidates:
            raise RuntimeError(f"No bundled test image found in {TEST_IMAGES_DIR}")
        image_path = candidates[0]

    result = classifier.predict(load_image(image_path), top_k=3)
    if len(result["predictions"]) != 3:
        raise RuntimeError(
            "Inference on the bundled test image did not return three predictions"
        )
    if any(
        not 0.0 <= float(item["confidence"]) <= 1.0 for item in result["predictions"]
    ):
        raise RuntimeError("Bundled test image returned a confidence outside 0 to 1")


def main() -> None:
    try:
        run_smoke_test()
    except Exception as exc:  # noqa: BLE001 - any startup or inference failure must become a non-zero smoke-test result
        print(f"Plant Disease Agent smoke test: FAIL ({exc})", file=sys.stderr)
        sys.exit(1)

    print("Plant Disease Agent smoke test: PASS")


if __name__ == "__main__":
    main()
