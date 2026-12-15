"""Generate golden fixtures for the mobile TypeScript port from the Python app.

Writes mobile/test/fixtures/images/*.png (pixels both sides read identically) and
mobile/test/fixtures/golden.json with, per image, the Python quality metrics,
reason codes, and (when the image passes) the model logits and the decision.
It also records Python's decision for a set of hand-made logit vectors so the
"ambiguous" path is covered. With the default thresholds (0.65 / 0.15) that path
is unreachable, because top-1 >= 0.65 forces a margin >= 0.30.

PNG fixtures matter: JPEG decoders differ by a few levels between Pillow and
other libraries, which flipped 2 of 49 decisions in the feasibility study.

Usage (from the repo root):
  .venv/bin/python mobile/scripts/make_golden.py
"""
from __future__ import annotations

import glob
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from app.image_quality import assess_image_quality  # noqa: E402
from app.inference import PlantDiseaseClassifier, Thresholds  # noqa: E402
from app.preprocessing import load_image, preprocess_image  # noqa: E402

OUT = ROOT / "mobile" / "test" / "fixtures"
IMG_OUT = OUT / "images"
TEST_IMAGES = ROOT / "data" / "test_images"
DEGRADED_BASES = 1  # degraded variants of this many accepted originals
ORIGINAL_LONG_EDGE = 256  # keeps the fixtures small; golden is computed on the saved PNG

REASON_CODES = [
    ("too small", "too_small"),
    ("too dark", "too_dark"),
    ("completely dark", "too_dark"),
    ("bright", "too_bright"),
    ("contrast", "low_contrast"),
    ("blurry", "too_blurry"),
    ("green leaf", "not_a_leaf"),
]


def code(reason: str) -> str:
    low = reason.lower()
    for needle, c in REASON_CODES:
        if needle in low:
            return c
    raise ValueError(f"unknown reason: {reason}")


class StubSession:
    """Lets PlantDiseaseClassifier.predict run on chosen logits."""

    def __init__(self, logits: np.ndarray):
        self.logits = logits

    def run(self, _outputs, _feeds):
        return [self.logits[None, :].astype(np.float32)]


def main() -> None:
    clf = PlantDiseaseClassifier(
        str(ROOT / "models" / "leafwise-24" / "plant_disease_fp32.onnx"),
        str(ROOT / "models" / "leafwise-24" / "labels.json"),
        knowledge_base_path=str(ROOT / "data" / "disease_info.json"),
    )
    real_session = clf.session
    IMG_OUT.mkdir(parents=True, exist_ok=True)
    for old in IMG_OUT.glob("*.png"):
        old.unlink()

    sources: list[tuple[str, Image.Image]] = []
    accepted_bases: list[str] = []
    for f in sorted(glob.glob(str(TEST_IMAGES / "licensed" / "originals" / "*.jpg"))):
        img = load_image(f)
        s = ORIGINAL_LONG_EDGE / max(img.size)
        if s < 1:
            img = img.resize((round(img.width * s), round(img.height * s)), Image.Resampling.BILINEAR)
        stem = Path(f).stem
        sources.append((f"original__{stem}.png", img))
        q = assess_image_quality(load_image(f))
        if q.accepted and len(accepted_bases) < DEGRADED_BASES:
            accepted_bases.append(stem)
    for base in accepted_bases:
        for f in sorted(glob.glob(str(TEST_IMAGES / "licensed" / "degraded" / f"{base}__*.jpg"))):
            sources.append((f"degraded__{Path(f).stem}.png", load_image(f)))
    for f in sorted(glob.glob(str(TEST_IMAGES / "*.png"))):
        sources.append((f"synthetic__{Path(f).stem}.png", load_image(f)))

    images = []
    for name, img in sources:
        path = IMG_OUT / name
        img.save(path, optimize=True)
        img = load_image(path)  # read back exactly what the TS side reads
        q = assess_image_quality(img)
        row = {
            "file": name,
            "accepted": q.accepted,
            "reasons": [code(r) for r in q.reasons],
            "metrics": {k: float(v) for k, v in q.metrics.items()},
        }
        if q.accepted:
            logits = real_session.run(None, {clf.input_name: preprocess_image(img)})[0][0]
            clf.session = StubSession(logits)
            pred = clf.predict(img)
            clf.session = real_session
            row["logits"] = [float(x) for x in logits]
            row["status"] = pred["status"]
            row["predictions"] = [{"label": p["label"], "confidence": float(p["confidence"])} for p in pred["predictions"]]
        images.append(row)

    rng = np.random.default_rng(7)
    n = len(clf.classes)
    cases = []

    def add(name: str, logits: np.ndarray, thresholds: tuple[float, float] = (0.65, 0.15)) -> None:
        clf.thresholds = Thresholds(*thresholds)
        clf.session = StubSession(logits)
        pred = clf.predict(Image.new("RGB", (8, 8)))
        cases.append({
            "name": name,
            "logits": [float(x) for x in logits],
            "status": pred["status"],
            "predictions": [{"label": p["label"], "confidence": float(p["confidence"])} for p in pred["predictions"]],
            "margin": float(pred["top_two_margin"]),
            "thresholds": {"minimum_confidence": thresholds[0], "minimum_margin": thresholds[1]},
        })

    one_hot = np.zeros(n, dtype=np.float32); one_hot[3] = 9
    add("confident", one_hot)
    two = np.zeros(n, dtype=np.float32); two[1] = 5; two[2] = 4.8
    add("two_close", two)
    flat = np.zeros(n, dtype=np.float32)
    add("flat", flat)
    for i in range(20):
        add(f"random_{i}", (rng.normal(0, 1, n) * rng.uniform(0.5, 4)).astype(np.float32))
    # With the default thresholds "ambiguous" cannot happen: top-1 >= 0.65 leaves at
    # most 0.35 for top-2, so the margin is >= 0.30. These cases use a lower
    # confidence bar to cover that branch of the port.
    for i in range(8):
        add(f"low_bar_random_{i}", (rng.normal(0, 1, n) * rng.uniform(1, 3)).astype(np.float32), (0.3, 0.15))
    add("low_bar_two_close", two, (0.3, 0.15))
    clf.thresholds = Thresholds()
    clf.session = real_session

    golden = {
        "generated_by": "mobile/scripts/make_golden.py",
        "classes": clf.classes,
        "thresholds": {"minimum_confidence": 0.65, "minimum_margin": 0.15},
        "images": images,
        "logit_cases": cases,
    }
    (OUT / "golden.json").write_text(json.dumps(golden, indent=1) + "\n")
    from collections import Counter
    print(len(images), "images", Counter(r.get("status", "quality_rejected") for r in images))
    print(len(cases), "logit cases", Counter(c["status"] for c in cases))
    print("fixture bytes", sum(os.path.getsize(p) for p in IMG_OUT.glob("*.png")))


if __name__ == "__main__":
    main()
