# Phase 11: Packaging and Deployment

## Target

```text
8 GB RAM
256 GB storage
CPU-only
No internet
```

## Needs

- application code;
- ONNX model;
- labels;
- disease knowledge;
- local UI assets;
- application dependencies.

## Tool

Use PyInstaller in directory mode first.

```bash
pyinstaller   --name PlantDiseaseAgent   --onedir   --add-data "models:models"   --add-data "data:data"   app/main.py
```

On Windows, `--add-data` may use `;` instead of `:`.

## Expected package

```text
dist/PlantDiseaseAgent/
├── PlantDiseaseAgent
├── models/
│   ├── plant_disease_fp32.onnx
│   └── labels.json
├── data/
│   └── disease_info.json
└── packaged dependencies
```

## Targets

```text
Model load: under 3 seconds
Prediction: under 1 second
RAM: under 500 MB
Model size: under 20 MB
```

## Clean-machine checks

- no Python development environment;
- no PyTorch;
- no dataset;
- no network;
- repeated inference stable;
- model loaded only once;
- invalid images do not crash the app.

## Creates

A distributable folder or ZIP for pilot testing.
