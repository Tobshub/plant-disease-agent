# Phase 7: ONNX Export

## Needs

- `training/export_onnx.py`
- best PyTorch weights
- prepared test split
- `models/labels.json`
- `onnx`
- `onnxruntime`

## Run

```python
!python -m training.export_onnx --overwrite
```

## Export contract

```text
Input name: image
Input shape: 1 × 3 × 224 × 224
Output name: logits
Output shape: 1 × 13
Opset: 17
```

## Creates

```text
artifacts/onnx_export/
├── plant_disease_fp32.onnx
├── export_report.json
├── verification_samples.json
└── labels.json
```

## Observed verification

```text
Model size: 5.85 MB
Samples checked: 50
Predicted-class matches: 50/50
Match rate: 100%
All outputs close: true
Maximum absolute difference: 0.0000534
ONNX Runtime CPU: 2.42 ms/image
PyTorch CPU: 9.87 ms/image
```

## Inspect report

```python
import json
print(json.dumps(
    json.load(open("artifacts/onnx_export/export_report.json")),
    indent=2
))
```

## Select application model

```python
!mkdir -p models
!cp artifacts/onnx_export/plant_disease_fp32.onnx   models/plant_disease_fp32.onnx
```

## Handoff

Offline inference needs only:

```text
models/plant_disease_fp32.onnx
models/labels.json
```

INT8 quantization is deferred.
