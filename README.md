# Plant Disease Agent

A CPU-friendly, fully offline plant-disease classifier prototype. Training happens on a GPU environment; inference is intended for an 8 GB RAM laptop using ONNX Runtime.

## Current status

Milestone 1 is implemented:

- Repository scaffold
- Hugging Face dataset inspector
- Automatic/overridable schema detection
- Plant, condition, class, source, and split reports
- Optional image integrity checks
- Rule-based prototype class selector
- Unit tests for label/schema utilities

## 1. Create the training environment

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements-training.txt
```

For Colab or Kaggle, upload/clone the repository and run the same `pip install` command.

## 2. Run a fast dataset smoke test

This streams only 1,000 records per split and avoids downloading the full dataset:

```bash
python -m training.inspect_dataset \
  --streaming \
  --max-examples-per-split 1000
```

Generated files:

```text
artifacts/inspection/
├── available_classes.json
├── class_counts.csv
├── condition_counts.csv
├── dataset_schema.json
├── plant_counts.csv
└── source_counts.csv
```

## 3. Run the complete inspection

```bash
python -m training.inspect_dataset
```

To decode every image and identify unreadable records:

```bash
python -m training.inspect_dataset --verify-images
```

If the dataset uses unexpected column names, inspect `dataset_schema.json`, then override them explicitly:

```bash
python -m training.inspect_dataset \
  --image-column image \
  --plant-column plant \
  --condition-column state \
  --source-column source
```

## 4. Select prototype classes

First inspect `plant_counts.csv` and `class_counts.csv`. Then choose locally relevant plant names exactly as normalized in those reports:

```bash
python -m training.select_classes \
  --plants cassava maize tomato pepper \
  --min-images 500 \
  --max-conditions-per-plant 5 \
  --target-class-count 20
```

This produces `data/selected_classes.json`. Review it manually before dataset preparation or training.

## 5. Run tests

```bash
pytest -q
```

## Design notes

- A class is represented as `plant___condition`.
- Actual observed combinations are counted; no plant/disease Cartesian product is invented.
- Hugging Face `ClassLabel` values are decoded into names where possible.
- The inspector can use a combined label column if separate plant/condition fields do not exist.
- Large datasets, checkpoints, and ONNX files are excluded from Git.

## Next implementation milestone

`training/prepare_dataset.py` will consume `data/selected_classes.json`, filter the source dataset, perform source-aware train/validation/test splitting, and save `labels.json` plus reproducible split manifests.
