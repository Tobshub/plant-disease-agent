# Experimental scaffolds

These modules are not on the runtime path. `app/` does not import them, and
they do not load or replace `models/plant_disease_fp32.onnx`.

- `two_stage.py` — plant classifier, then a plant-specific disease classifier.
- `non_leaf.py` — leaf versus non-leaf gate ahead of the disease model.

Both raise `NotImplementedError`. They exist so later work has a place to
start without changing the hackathon demo.
