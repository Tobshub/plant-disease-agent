# Plant Disease Agent

A fully offline, CPU-friendly plant-leaf disease classifier. Take a photo of a
leaf, get a top-3 prediction with confidence, and see locally-stored guidance
— all without an internet connection or any external AI service.

The public page is [LeafWise](landing/README.md), in `landing/`. From that folder the build command is `npm run build` and the output directory is `dist`.

## Problem

Smallholder farmers often can't get a fast, affordable second opinion on a
sick-looking crop. Cloud-based diagnosis tools need a data connection and send
images to a remote service, which isn't always available, fast, or trusted in
the field.

## Solution

Plant Disease Agent runs a small MobileNetV3-Small model, exported to ONNX,
entirely on-device via ONNX Runtime's CPU provider. A Gradio interface lets
someone upload or capture a leaf photo and get:

- A top-3 ranked prediction with confidence
- A clear **accepted / ambiguous / uncertain** status, so low-confidence
  results are never presented as a diagnosis
- Locally stored disease guidance (summary, signs, recommended actions, photo
  advice, and a safety disclaimer) pulled from a bundled knowledge base

## Why offline matters

- No data connection required in the field
- No image ever leaves the device
- No dependency on a third-party AI API being up, affordable, or trusted
- Fully reproducible, auditable behavior (see [`docs/offline-verification.md`](docs/offline-verification.md))

## Supported crops & conditions (13 classes)

| Plant   | Conditions |
|---------|------------|
| Cassava | Healthy, Mosaic Virus, Green Mottle, Brown Streak, Bacterial Blight |
| Corn    | Healthy, Rust, Northern Leaf Blight, Gray Leaf Spot |
| Pepper  | Healthy, Bacterial Spot |
| Tomato  | Healthy, Late Blight |

This list is derived from `models/labels.json` at runtime — the app's
"Supported crops & conditions" panel always reflects the actual model, not a
hand-maintained copy. Any other crop or condition is outside this
prototype's scope and may produce unreliable results.

## What a result looks like

These screenshots use the synthetic fixtures in `data/test_images/`, not field photos.

![Accepted result for a synthetic in-focus frame](docs/images/accepted-result.png)

![Uncertain result, shown as not a diagnosis](docs/images/uncertain-result.png)

![Dark frame rejected before the model runs](docs/images/quality-rejected.png)

The noise frame above is accepted as tomato healthy. That is a real limitation of this prototype: a sharp picture of something other than a supported leaf can still clear the confidence check. Low-confidence results are labeled "Not a diagnosis," and dark, bright, blurry, tiny, or low-contrast frames are rejected first.

## Architecture

**Runtime (inference) pipeline:**

```mermaid
flowchart TD
    A[Leaf image] --> B[Image quality validation]
    B --> C[Resize + normalize]
    C --> D[MobileNetV3-Small FP32 ONNX]
    D --> E[ONNX Runtime CPU]
    E --> F[Softmax + top-3]
    F --> G[Confidence / ambiguity checks]
    G --> H[Local disease knowledge base]
    H --> I[Offline user result]
```

**Training pipeline:**

```mermaid
flowchart TD
    A[Unified plant disease dataset] --> B[Class selection]
    B --> C[Balanced dataset preparation]
    C --> D[MobileNetV3-Small transfer learning]
    D --> E[Evaluation]
    E --> F[ONNX export]
    F --> G[Offline application]
```

## Model

- Architecture: MobileNetV3-Small (transfer learning), exported to ONNX
- Input: `1 × 3 × 224 × 224`, ImageNet normalization
- Runtime: ONNX Runtime, CPU execution provider only
- Dataset: a unified Hugging Face plant-disease dataset, filtered down to 13
  cassava/corn/pepper/tomato classes (see `docs/02-dataset-inspection.md` –
  `docs/04-dataset-preparation.md` for the full selection process)

### Current test metrics

| Metric | Value |
|---|---|
| Top-1 test accuracy | ~82.9% |
| Top-3 test accuracy | ~97.5% |
| Macro F1 | ~84.4% |
| FP32 ONNX model size | ~5.85 MB |
| ONNX verification | 50/50 sample predictions matched PyTorch |
| Local inference latency | ~5 ms/image on the development machine |

## Installation & quick start

```bash
git clone https://github.com/Tobshub/plant-disease-agent.git
cd plant-disease-agent

python -m venv .venv
source .venv/bin/activate

pip install -r requirements-app.txt
python -m app.main --open-browser
```

This installs only the runtime dependencies (`onnxruntime`, `numpy`,
`Pillow`, `gradio`). PyTorch, torchvision, datasets, scikit-learn, and
matplotlib are training-only and live in `requirements-training.txt`.

Paths to the model, labels, and knowledge base are resolved from the
repository location, so the app does not depend on the current working
directory. It binds to `127.0.0.1`, disables Gradio sharing and analytics,
and uses system fonts so the interface does not request a font CDN.

Useful flags:

```bash
python -m app.main --threads 2
python -m app.main --no-logging
```

Or, with the included `Makefile`:

```bash
make install
make run
```

Run the test suite:

```bash
make test
```

Run the pre-demo smoke test:

```bash
make smoke-test
```

Benchmark inference latency against a directory of images. Compare thread
counts with `--compare-threads 1,2,4` (the report is written to
`artifacts/local_benchmark.json`, which Git ignores):

```bash
make benchmark
python -m app.benchmark data/test_images --compare-threads 1,2,4
```

`data/test_images/` holds synthetic fixtures used by the smoke test and
benchmark (a clear frame plus blurry, dark, bright, and tiny frames). They
are generated images, not real crop photos. See
[`data/test_images/README.md`](data/test_images/README.md).

## Offline verification

The app binds to `127.0.0.1` with Gradio's public-sharing feature disabled,
and every model/label/knowledge-base file is read from local disk. See
[`docs/offline-verification.md`](docs/offline-verification.md) for the code-level
audit and the manual "disconnect the network and run it" test procedure.

## Training & evaluation

Training requires a separate, heavier dependency set:

```bash
pip install -r requirements-training.txt
```

The full training pipeline (dataset inspection → class selection → dataset
preparation → training → evaluation → ONNX export) is documented step by step
in `docs/01-environment-setup.md` through `docs/07-onnx-export.md`, with the
corresponding scripts in `training/`:

```bash
python -m training.inspect_dataset
python -m training.select_classes --plants cassava maize tomato pepper ...
python -m training.prepare_dataset
python -m training.train
python -m training.evaluate
python -m training.export_onnx
```

This prototype's committed model and label mapping (`models/plant_disease_fp32.onnx`,
`models/labels.json`) should not be retrained, quantized, or replaced without
an explicit decision to do so.

## Limitations & safety disclaimer

- Only recognizes the 13 listed plant-condition classes; any other subject
  (unsupported crop, non-plant object, multiple leaves, etc.) can still
  produce a low-confidence or misleading top class, which is why uncertain
  and ambiguous results are visually and behaviorally distinct from accepted
  ones.
- A prediction is **not** a definitive diagnosis. For serious, spreading, or
  high-impact cases, consult a qualified agricultural professional.
- Image-quality checks catch blur, extreme darkness/brightness, low contrast,
  tiny images, and frames with almost no green leaf. A sharp green leaf of
  an untrained plant, such as banana or spinach, can still be accepted.
  Details from Wikimedia test photos are in
  [`docs/licensed_photo_results.md`](docs/licensed_photo_results.md).

## Future improvements

- A two-stage classifier (plant classifier → plant-specific disease
  classifier) to reduce impossible cross-plant predictions — deferred,
  not required for this submission.
- A dedicated leaf/non-leaf detector ahead of the disease classifier —
  deferred; the current image-quality checks and confidence/ambiguity
  thresholds are considered sufficient for this prototype.
- Packaging as a standalone desktop build (PyInstaller) — a directory-mode
  spec is in `packaging/`, and path resolution is ready for a frozen build.
  It has not been verified on a clean machine. The supported demo path is
  still `pip install -r requirements-app.txt` and `python -m app.main`.

## License

Not yet decided for this prototype.
