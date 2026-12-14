from __future__ import annotations

import sys
from pathlib import Path

from app.inference import PlantDiseaseClassifier
from app.knowledge_base import KnowledgeBase
from app.preprocessing import load_image

MODEL_PATH = Path("models/plant_disease_fp32.onnx")
LABELS_PATH = Path("models/labels.json")
KNOWLEDGE_BASE_PATH = Path("data/disease_info.json")
TEST_IMAGES_DIR = Path("data/test_images")
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
EXPECTED_CLASS_COUNT = 13


def run_smoke_test() -> None:
    if not MODEL_PATH.exists():
        raise RuntimeError(f"ONNX model not found: {MODEL_PATH}")
    if not LABELS_PATH.exists():
        raise RuntimeError(f"Labels file not found: {LABELS_PATH}")
    if not KNOWLEDGE_BASE_PATH.exists():
        raise RuntimeError(f"Knowledge-base file not found: {KNOWLEDGE_BASE_PATH}")

    classifier = PlantDiseaseClassifier(MODEL_PATH, LABELS_PATH)

    if len(classifier.classes) != EXPECTED_CLASS_COUNT:
        raise RuntimeError(f"Expected {EXPECTED_CLASS_COUNT} classes, found {len(classifier.classes)}")

    knowledge_base = KnowledgeBase(KNOWLEDGE_BASE_PATH, expected_labels=classifier.classes)
    if len(knowledge_base) != EXPECTED_CLASS_COUNT:
        raise RuntimeError("Knowledge base does not cover all model classes")

    output_shape = classifier.session.get_outputs()[0].shape
    if output_shape[-1] not in (None, EXPECTED_CLASS_COUNT):
        raise RuntimeError(f"Model output has {output_shape[-1]} classes, expected {EXPECTED_CLASS_COUNT}")

    test_images = []
    if TEST_IMAGES_DIR.exists():
        test_images = sorted(p for p in TEST_IMAGES_DIR.glob("*") if p.suffix.lower() in IMAGE_EXTENSIONS)

    if test_images:
        image = load_image(test_images[0])
        result = classifier.predict(image, top_k=3)
        if not result["predictions"]:
            raise RuntimeError("Inference on the bundled test image produced no predictions")
    else:
        print(f"Note: no images found in {TEST_IMAGES_DIR}, skipping bundled-image inference check.")


def main() -> None:
    try:
        run_smoke_test()
    except Exception as exc:
        print(f"Plant Disease Agent smoke test: FAIL ({exc})", file=sys.stderr)
        sys.exit(1)

    print("Plant Disease Agent smoke test: PASS")


if __name__ == "__main__":
    main()
