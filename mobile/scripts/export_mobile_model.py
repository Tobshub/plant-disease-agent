"""Build the on-device model for the LeafWise mobile app.

Reads (never writes) models/leafwise-24/plant_disease_fp32.onnx and
models/leafwise-24/labels.json at the repo root and produces mobile/assets/model/leafwise.onnx plus model-manifest.json.

What the mobile model adds around the original network:
  pixels  float32 [1, H, W, 3], RGB values 0-255 of the analysis image (long edge <= 512)
  -> Resize to 224x224 (bilinear, antialias=1, half_pixel, aspect ratio NOT kept, like PIL)
  -> (x - mean*255) / (std*255)  (ImageNet normalisation)
  -> NHWC to NCHW -> original network (weights stored as float16, inputs/outputs stay float32)
  logits  float32 [1, num_classes]

Doing the resize inside the graph means every phone resizes the same way as the
Python app (PIL bilinear with antialiasing). Plain native resizers changed the
model's answer on 8-21% of test images in the feasibility study.

int8 quantisation is deliberately NOT offered: it broke the original 13-class
model (4-6 of 27 top-1 answers kept) and the 24-class model (6.4% test top-1).

Usage (from the repo root):
  python -m venv .venv && .venv/bin/pip install -r mobile/scripts/requirements.txt
  .venv/bin/python mobile/scripts/export_mobile_model.py            # build + parity check
  .venv/bin/python mobile/scripts/export_mobile_model.py --fp32     # keep float32 weights (6 MB)
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import onnx
from onnx import TensorProto
from onnx import helper as h
from onnx import numpy_helper as nh

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from app.image_quality import assess_image_quality  # noqa: E402
from app.inference import Thresholds, softmax  # noqa: E402
from app.preprocessing import IMAGENET_MEAN, IMAGENET_STD, load_image, preprocess_image  # noqa: E402

MODEL_DIR = ROOT / "models" / "leafwise-24"
SOURCE_MODEL = MODEL_DIR / "plant_disease_fp32.onnx"
LABELS = MODEL_DIR / "labels.json"
OUT_DIR = ROOT / "mobile" / "assets" / "model"
OUT_MODEL = OUT_DIR / "leafwise.onnx"
OUT_MANIFEST = OUT_DIR / "model-manifest.json"
INPUT_NAME = "pixels"
ANALYSIS_LONG_EDGE = 512


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(fp16: bool) -> onnx.ModelProto:
    base = onnx.load(str(SOURCE_MODEL))
    if fp16:
        import warnings

        from onnxconverter_common import float16

        warnings.filterwarnings("ignore", module="onnxconverter_common")

        base = float16.convert_float_to_float16(base, keep_io_types=True)
    g = base.graph
    old_in = g.input[0].name
    for node in g.node:
        for i, name in enumerate(node.input):
            if name == old_in:
                node.input[i] = "image_norm_nchw"
    mean = nh.from_array((IMAGENET_MEAN * 255).astype(np.float32).reshape(1, 1, 1, 3), "lw_mean255")
    std = nh.from_array((IMAGENET_STD * 255).astype(np.float32).reshape(1, 1, 1, 3), "lw_std255")
    sizes = nh.from_array(np.array([1, 224, 224, 3], dtype=np.int64), "lw_out_sizes")
    pre = [
        h.make_node(
            "Resize", [INPUT_NAME, "", "", "lw_out_sizes"], ["lw_resized"],
            mode="linear", antialias=1, coordinate_transformation_mode="half_pixel", name="lw_resize",
        ),
        h.make_node("Sub", ["lw_resized", "lw_mean255"], ["lw_centered"], name="lw_sub"),
        h.make_node("Div", ["lw_centered", "lw_std255"], ["lw_normed"], name="lw_div"),
        h.make_node("Transpose", ["lw_normed"], ["image_norm_nchw"], perm=[0, 3, 1, 2], name="lw_nchw"),
    ]
    new_in = h.make_tensor_value_info(INPUT_NAME, TensorProto.FLOAT, [1, "H", "W", 3])
    graph = h.make_graph(
        pre + list(g.node), "leafwise_mobile", [new_in], list(g.output),
        initializer=list(g.initializer) + [mean, std, sizes], value_info=list(g.value_info),
    )
    opsets = [o for o in base.opset_import if o.domain not in ("", "ai.onnx")]
    model = h.make_model(graph, opset_imports=[h.make_opsetid("", 18)] + opsets, producer_name="leafwise-mobile-export")
    model.ir_version = 8
    onnx.checker.check_model(model)
    return model


def analysis_image(img):
    from PIL import Image

    scale = ANALYSIS_LONG_EDGE / max(img.size)
    if scale < 1:
        img = img.resize((round(img.width * scale), round(img.height * scale)), Image.Resampling.BILINEAR)
    return img


def status(p: np.ndarray, t: Thresholds) -> str:
    top = np.sort(p)[::-1]
    if top[0] < t.minimum_confidence:
        return "uncertain"
    if top[0] - top[1] < t.minimum_margin:
        return "ambiguous"
    return "accepted"


def parity(model_path: Path) -> dict:
    import onnxruntime as ort

    ref = ort.InferenceSession(str(SOURCE_MODEL), providers=["CPUExecutionProvider"])
    mob = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])
    files = sorted(glob.glob(str(ROOT / "data" / "test_images" / "**" / "*.jpg"), recursive=True))
    files += sorted(glob.glob(str(ROOT / "data" / "test_images" / "*.png")))
    t = Thresholds()
    top1 = same_status = 0
    max_dp = 0.0
    rows = []
    for f in files:
        img = analysis_image(load_image(f))
        if not assess_image_quality(img).accepted:
            continue  # the app never runs the model on these
        p_ref = softmax(ref.run(None, {"image": preprocess_image(img)})[0])[0]
        px = np.asarray(img, dtype=np.float32)[None]
        p_mob = softmax(mob.run(None, {INPUT_NAME: px})[0])[0]
        dp = float(np.abs(p_ref - p_mob).max())
        max_dp = max(max_dp, dp)
        top1 += int(p_ref.argmax() == p_mob.argmax())
        same_status += int(status(p_ref, t) == status(p_mob, t))
        rows.append((os.path.relpath(f, ROOT), dp))
    return {"images": len(rows), "note": "images that pass the quality gate at 512 px", "top1_same": top1, "status_same": same_status, "max_prob_diff": round(max_dp, 4)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fp32", action="store_true", help="keep float32 weights")
    ap.add_argument("--min-top1", type=float, default=0.95, help="fail if top-1 agreement is below this share")
    args = ap.parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    model = build(fp16=not args.fp32)
    onnx.save(model, str(OUT_MODEL))
    labels = json.loads(LABELS.read_text())["classes"]
    report = parity(OUT_MODEL)
    manifest = {
        "file": OUT_MODEL.name,
        "bytes": OUT_MODEL.stat().st_size,
        "sha256": sha256(OUT_MODEL),
        "weights": "float32" if args.fp32 else "float16",
        "source_model": SOURCE_MODEL.relative_to(ROOT).as_posix(),
        "source_sha256": sha256(SOURCE_MODEL),
        "labels_sha256": sha256(LABELS),
        "num_classes": len(labels),
        "input": {"name": INPUT_NAME, "dtype": "float32", "layout": "NHWC", "range": "0-255 RGB", "max_long_edge": ANALYSIS_LONG_EDGE},
        "output": {"name": "logits", "dtype": "float32", "shape": [1, len(labels)]},
        "opset": 18,
        "parity_vs_python": report,
    }
    OUT_MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))
    if report["top1_same"] < args.min_top1 * report["images"]:
        sys.exit("parity check failed: top-1 agreement below threshold")


if __name__ == "__main__":
    main()
