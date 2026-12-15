# -*- mode: python ; coding: utf-8 -*-
"""Directory-mode bundle for the offline app.

Not verified on a clean machine. See packaging/README.md.
"""

from PyInstaller.utils.hooks import collect_all

datas = [
    ("models/leafwise-24/plant_disease_fp32.onnx", "models/leafwise-24"),
    ("models/leafwise-24/labels.json", "models/leafwise-24"),
    ("data/disease_info.json", "data"),
]
binaries = []
hiddenimports = []

for package in ("gradio", "gradio_client", "safehttpx", "groovy"):
    package_datas, package_binaries, package_hidden = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hidden

a = Analysis(
    ["app/main.py"],
    pathex=["."],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["torch", "torchvision", "matplotlib", "sklearn", "datasets"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PlantDiseaseAgent",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="PlantDiseaseAgent",
)
