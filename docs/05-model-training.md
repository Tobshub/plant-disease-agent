# Phase 5: Model Training

## Needs

- `training/train.py`
- prepared dataset
- `models/labels.json`
- `data/training_config.json`
- CUDA GPU recommended

## Create configuration

```python
import json
from pathlib import Path

config = {
    "dataset_path": "artifacts/prepared_dataset/dataset",
    "labels_path": "models/labels.json",
    "output_dir": "artifacts/training",
    "model_name": "mobilenet_v3_small",
    "pretrained": True,
    "image_size": 224,
    "batch_size": 32,
    "num_workers": 2,
    "head_epochs": 5,
    "head_learning_rate": 0.001,
    "finetune_epochs": 10,
    "finetune_learning_rate": 0.0002,
    "weight_decay": 0.0001,
    "early_stopping_patience": 3,
    "random_seed": 42
}

Path("data/training_config.json").write_text(
    json.dumps(config, indent=2)
)
```

## Dry run

```python
!python -m training.train --dry-run --overwrite
```

## Full training

```python
!python -m training.train --overwrite
```

## Training design

Stage A:

```text
Train classifier head
Epochs: 5
Learning rate: 0.001
```

Stage B:

```text
Fine-tune full model
Epochs: up to 10
Learning rate: 0.0002
```

The script also uses class weighting, mixed precision, early stopping, and validation macro F1 for best-checkpoint selection.

## Creates

```text
artifacts/training/
├── best_model.pt
├── best_model_weights.pt
├── last_checkpoint.pt
├── history.json
├── history.csv
├── labels.json
└── training_config.json
```

Observed best epoch:

```text
Global epoch 14
Validation accuracy: 83.49%
Validation macro F1: 84.61%
Validation loss: 0.4891
```

## Find best epoch

```python
import json

history = json.load(open("artifacts/training/history.json"))
best = max(history, key=lambda row: row["validation_macro_f1"])
print(best)
```

## Handoff

Evaluation and ONNX export use:

```text
artifacts/training/best_model_weights.pt
```

Do not assume the final epoch is best.
