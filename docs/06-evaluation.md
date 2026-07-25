# Phase 6: Evaluation

## Needs

- `training/evaluate.py`
- `best_model_weights.pt`
- untouched test split
- `models/labels.json`

## Run

```python
!python -m training.evaluate --overwrite
```

## Creates

```text
artifacts/evaluation/
├── metrics.json
├── evaluation_report.json
├── per_class_metrics.csv
├── predictions.csv
├── confusion_matrix.csv
├── confusion_matrix.png
└── confusion_matrix_normalized.png
```

## Inspect headline metrics

```python
import json
print(json.dumps(
    json.load(open("artifacts/evaluation/metrics.json")),
    indent=2
))
```

Observed:

```text
Samples: 3,256
Accuracy: 82.86%
Top-3 accuracy: 97.54%
Macro F1: 84.40%
Weighted F1: 83.00%
```

## Inspect weakest classes

```python
import pandas as pd

metrics = pd.read_csv(
    "artifacts/evaluation/per_class_metrics.csv"
)
display(metrics.sort_values("recall"))
```

## Main finding

Most non-cassava classes achieved about 92–99% F1. Cassava classes confused one another, especially healthy, bacterial blight, brown streak, and green mottle.

Important confusion rates included:

```text
healthy → bacterial blight: 14.9%
green mottle → healthy: 15.3%
bacterial blight → healthy: 21.2%
```

## Robust cassava confusion script

```python
import json
import pandas as pd

labels = json.load(open("models/labels.json"))["classes"]
cm = pd.read_csv(
    "artifacts/evaluation/confusion_matrix.csv",
    header=None
).astype(int)

if cm.shape != (len(labels), len(labels)):
    raise ValueError(f"Unexpected matrix shape: {cm.shape}")

cm.index = labels
cm.columns = labels

cassava = [
    "cassava___healthy",
    "cassava___mosaic_virus",
    "cassava___green_mottle",
    "cassava___brown_streak",
    "cassava___bacterial_blight",
]

raw = cm.loc[cassava, cassava]
normalized = raw.div(cm.loc[cassava].sum(axis=1), axis=0)

display(raw)
display(normalized.round(3))
```

## Handoff

The best checkpoint proceeds to ONNX export. Evaluation findings inform uncertainty thresholds, top-three display, and field-testing priorities.
