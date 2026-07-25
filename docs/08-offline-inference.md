# Phase 8: Offline Inference

## Needs

- `app/preprocessing.py`
- `app/inference.py`
- `models/plant_disease_fp32.onnx`
- `models/labels.json`
- application dependencies

## Install

```python
!pip install -r requirements-app.txt
```

## Test with an image

```python
from google.colab import files
uploaded = files.upload()
image_path = next(iter(uploaded))
```

```python
!python -m app.inference "$image_path"
```

## Processing contract

1. Decode image
2. Convert to RGB
3. Resize/crop to 224 × 224
4. Convert to float
5. Change to CHW
6. Apply ImageNet normalization
7. Add batch dimension
8. Run ONNX Runtime
9. Apply softmax
10. Return top three
11. Apply confidence and margin thresholds

## Status logic

```python
if top_confidence < 0.65:
    status = "uncertain"
elif top_confidence - second_confidence < 0.15:
    status = "ambiguous"
else:
    status = "accepted"
```

These are starting thresholds and must be calibrated with field data.

## Example result

```json
{
  "status": "accepted",
  "plant": "Tomato",
  "condition": "Late Blight",
  "confidence": 0.9288,
  "top_two_margin": 0.8577,
  "inference_ms": 5.55
}
```

## Required negative tests

- hand;
- soil;
- flower;
- paper;
- unsupported crop;
- blurry image;
- very dark image;
- multiple leaves.

A closed-set classifier always chooses a known class, so uncertainty handling is mandatory.

## Handoff

The prediction object goes to the knowledge base and UI.
