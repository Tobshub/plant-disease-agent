# Phase 4: Dataset Preparation

## Needs

- `training/prepare_dataset.py`
- `data/selected_classes.json`
- `data/prepare_config.json`
- Hugging Face dataset access

## Create configuration

```python
import json
from pathlib import Path

config = {
    "dataset_name": "cqin/unified_plant_disease",
    "selected_classes_file": "data/selected_classes.json",
    "minimum_images_per_class": 500,
    "maximum_images_per_class": 2500,
    "train_ratio": 0.70,
    "validation_ratio": 0.15,
    "test_ratio": 0.15,
    "random_seed": 42,
    "image_size": 224
}

Path("data").mkdir(exist_ok=True)
Path("data/prepare_config.json").write_text(
    json.dumps(config, indent=2)
)
```

## Run

```python
!python -m training.prepare_dataset
```

To replace an existing prepared dataset:

```python
!python -m training.prepare_dataset --overwrite
```

## What it does

- loads all source splits;
- resolves columns;
- filters to selected classes;
- rejects classes below 500 images;
- caps classes at 2,500 images;
- converts images to RGB;
- makes deterministic source-aware 70/15/15 splits;
- assigns numeric IDs;
- saves a Hugging Face `DatasetDict`;
- saves manifests, labels, and a summary.

## Creates

```text
artifacts/prepared_dataset/
├── dataset/
├── labels.json
├── summary.json
└── manifests/
    ├── train.csv
    ├── validation.csv
    └── test.csv

models/labels.json
```

Observed totals:

```text
Train: 15,223
Validation: 3,270
Test: 3,256
Total: 21,749
Corrupt images: 0
```

## Verify

```python
import json
print(json.dumps(
    json.load(open("artifacts/prepared_dataset/summary.json")),
    indent=2
))
```

## Storage

The prepared dataset used about 2.9 GB. Ensure sufficient free space before running.

## Handoff

Training reads `artifacts/prepared_dataset/dataset` and `models/labels.json`.
