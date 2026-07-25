# Phase 2: Dataset Inspection

## Needs

- `training/inspect_dataset.py`
- Hugging Face dataset `cqin/unified_plant_disease`
- Training dependencies

## Purpose

Discover the real schema, crops, conditions, class combinations, counts, and source distribution before selecting classes.

## Step 1: smoke test

```python
!python -m training.inspect_dataset   --streaming   --max-examples-per-split 1000
```

This verifies the code only. Do not use sampled counts for final decisions.

## Step 2: full inspection

```python
!python -m training.inspect_dataset
```

## Creates

```text
artifacts/inspection/
├── plant_counts.csv
├── class_counts.csv
├── condition_counts.csv
├── source_counts.csv
├── available_classes.json
└── dataset_schema.json
```

## Inspect results

```python
import pandas as pd

plant_counts = pd.read_csv("artifacts/inspection/plant_counts.csv")
class_counts = pd.read_csv("artifacts/inspection/class_counts.csv")

display(plant_counts)
display(class_counts.sort_values("count", ascending=False).head(100))
```

Expected resolved columns:

```text
image: image
plant: plant
condition: state
source: source
```

## Handoff

`class_counts.csv`, `plant_counts.csv`, and `source_counts.csv` feed class selection.

## Preserve

```python
!mkdir -p /content/drive/MyDrive/plant-disease-agent
!cp -r artifacts/inspection /content/drive/MyDrive/plant-disease-agent/
```
