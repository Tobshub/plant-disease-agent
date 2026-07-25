# Phase 14: Full Reproduction Checklist

## Setup

```python
from google.colab import drive
drive.mount("/content/drive")
```

```python
!git clone https://github.com/YOUR_USERNAME/plant-disease-agent.git
%cd plant-disease-agent
!pip install -r requirements-training.txt
```

## Inspect

```python
!python -m training.inspect_dataset
```

## Prepare

```python
!python -m training.prepare_dataset --overwrite
```

Expected:

```text
Train: 15,223
Validation: 3,270
Test: 3,256
```

## Train

Choose L4 GPU, then:

```python
!python -m training.train --dry-run --overwrite
!python -m training.train --overwrite
```

## Evaluate

```python
!python -m training.evaluate --overwrite
```

Expected approximate metrics:

```text
Accuracy: 82.9%
Top-3 accuracy: 97.5%
Macro F1: 84.4%
```

## Export

```python
!python -m training.export_onnx --overwrite
```

Expected:

```text
Model size: about 5.85 MB
Prediction parity: 100% on 50 verification images
```

## Install application dependencies

```python
!pip install -r requirements-app.txt
```

## Copy runtime model

```python
!mkdir -p models
!cp artifacts/onnx_export/plant_disease_fp32.onnx   models/plant_disease_fp32.onnx
```

## Test inference

```python
from google.colab import files
uploaded = files.upload()
image_path = next(iter(uploaded))
```

```python
!python -m app.inference "$image_path"
```

## Preserve artifacts

```python
!mkdir -p /content/drive/MyDrive/plant-disease-agent
!cp -r artifacts/inspection /content/drive/MyDrive/plant-disease-agent/
!cp -r artifacts/training /content/drive/MyDrive/plant-disease-agent/
!cp -r artifacts/evaluation /content/drive/MyDrive/plant-disease-agent/
!cp -r artifacts/onnx_export /content/drive/MyDrive/plant-disease-agent/
```

## Final deployment needs only

```text
app code
models/plant_disease_fp32.onnx
models/labels.json
data/disease_info.json
requirements-app.txt dependencies
```

It does not need PyTorch, CUDA, Hugging Face datasets, checkpoints, the prepared dataset, or internet access.
