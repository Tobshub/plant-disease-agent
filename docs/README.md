# Plant Disease Agent Documentation

This directory documents the complete offline plant-disease prototype pipeline.

## Reading order

1. `01-environment-setup.md`
2. `02-dataset-inspection.md`
3. `03-class-selection.md`
4. `04-dataset-preparation.md`
5. `05-model-training.md`
6. `06-evaluation.md`
7. `07-onnx-export.md`
8. `08-offline-inference.md`
9. `09-knowledge-base.md`
10. `10-offline-interface.md`
11. `11-packaging-and-deployment.md`
12. `12-field-testing-and-feedback.md`
13. `13-repository-management.md`
14. `14-reproduction-checklist.md`

## Pipeline

```text
Inspection → class selection → preparation → training → evaluation
→ ONNX export → offline inference → knowledge base → UI
→ packaging → field testing
```

## Current prototype

```text
Architecture: MobileNetV3-Small
Classes: 13
Runtime: ONNX Runtime CPU
Input: 1 × 3 × 224 × 224
Model: models/plant_disease_fp32.onnx
Model size: about 5.85 MB
Test accuracy: 82.86%
Top-3 accuracy: 97.54%
Macro F1: 84.40%
```

INT8 quantization is deferred because the FP32 model is already small and fast.
