#!/usr/bin/env bash
# Build a directory-mode bundle. Requires PyInstaller in the active environment.
# This script is not part of the verified runtime path (see packaging/README.md).
set -euo pipefail
cd "$(dirname "$0")/.."
python -m PyInstaller packaging/PlantDiseaseAgent.spec --noconfirm --clean
echo "Bundle directory: dist/PlantDiseaseAgent"
