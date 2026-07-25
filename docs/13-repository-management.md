# Phase 13: Repository and Artifact Management

## Commit

```text
app/
training/
tests/
docs/
data/selected_classes.json
data/prepare_config.json
data/training_config.json
models/labels.json
models/plant_disease_fp32.onnx
requirements-training.txt
requirements-app.txt
README.md
.gitignore
```

Also commit useful small reports:

```text
artifacts/inspection/
artifacts/evaluation/metrics.json
artifacts/evaluation/per_class_metrics.csv
artifacts/evaluation/confusion_matrix.csv
artifacts/evaluation/confusion_matrix.png
artifacts/evaluation/confusion_matrix_normalized.png
artifacts/onnx_export/export_report.json
artifacts/onnx_export/verification_samples.json
artifacts/training/history.json
artifacts/training/history.csv
```

## Do not commit

```text
artifacts/prepared_dataset/dataset/
artifacts/prepared_dataset/manifests/
artifacts/training/*.pt
artifacts/training/checkpoints/
dataset/
checkpoints/
.cache/
huggingface/
.venv/
__pycache__/
```

## Recommended `.gitignore`

```gitignore
__pycache__/
*.py[cod]
.venv/
venv/
.pytest_cache/
.cache/
huggingface/
dataset/
datasets/
artifacts/prepared_dataset/dataset/
artifacts/prepared_dataset/manifests/
checkpoints/
artifacts/training/*.pt
artifacts/training/checkpoints/
*.pth
artifacts/onnx_export/*.onnx
!models/plant_disease_fp32.onnx
.ipynb_checkpoints/
.DS_Store
Thumbs.db
*.log
```

## Check large files

```bash
find . -type f -size +20M -not -path "./.git/*"
git status
```

Avoid `git add .` until the ignore rules are verified.
