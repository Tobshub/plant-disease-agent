# Packaging

`paths.py` resolves the model, labels, knowledge base, and runtime directory
both for a normal checkout and for a PyInstaller build (`sys.frozen` /
`sys._MEIPASS` for reads, the executable's folder for logs).

`PlantDiseaseAgent.spec` is a directory-mode spec. It bundles:

- `models/leafwise-24/plant_disease_fp32.onnx`
- `models/leafwise-24/labels.json`
- `data/disease_info.json`

Build from the repository root:

```bash
pip install pyinstaller
bash packaging/build.sh
```

The expected layout is `dist/PlantDiseaseAgent/` with the executable plus the
bundled `models/` and `data/` files.

This package has not been built or tested on a clean machine. The supported
way to run the app remains:

```bash
pip install -r requirements-app.txt
python -m app.main
```
