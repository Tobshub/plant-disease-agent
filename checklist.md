# Plant Disease Agent — Engineering Submission Checklist

This checklist is intended for a coding agent to take the current Plant Disease Agent repository from the working prototype state to hackathon-submission readiness.

## Current working state

The repository already has:

- [x] Dataset inspection tooling
- [x] Dataset preparation pipeline
- [x] MobileNetV3-Small training pipeline
- [x] Evaluation pipeline
- [x] PyTorch → ONNX export
- [x] Verified FP32 ONNX model
- [x] Local ONNX Runtime inference
- [x] Top-3 predictions
- [x] Confidence and ambiguity handling
- [x] Offline disease knowledge base
- [x] Local Gradio interface
- [x] Support for 13 plant-condition classes across cassava, corn, pepper, and tomato

Current model metrics:

- Top-1 test accuracy: ~82.9%
- Top-3 test accuracy: ~97.5%
- Macro F1: ~84.4%
- FP32 ONNX model size: ~5.85 MB
- ONNX verification: 50/50 sample predictions matched PyTorch
- Local ONNX inference observed around 5 ms per image on the development machine

---

# P0 — Must Complete Before Submission

## 1. Add input-quality validation

Implement pre-inference checks so obviously poor images are rejected before model inference.

### Required checks

- [ ] Reject unreadable/corrupt images
- [ ] Reject extremely small images
- [ ] Detect excessive blur
- [ ] Detect images that are almost completely dark
- [ ] Detect images that are almost completely bright
- [ ] Detect extremely low-contrast images

### Suggested implementation

Create:

```text
app/image_quality.py
```

Suggested API:

```python
from dataclasses import dataclass
from PIL import Image

@dataclass
class ImageQualityResult:
    accepted: bool
    reasons: list[str]
    metrics: dict[str, float]

def assess_image_quality(image: Image.Image) -> ImageQualityResult:
    ...
```

Suggested metrics:

- Width and height
- Mean grayscale brightness
- Bright-pixel ratio
- Dark-pixel ratio
- Standard deviation / contrast
- Variance of Laplacian for blur

Use OpenCV only if necessary. Prefer NumPy + Pillow where practical to keep runtime dependencies small.

### Acceptance criteria

- [ ] Clear phone photos pass
- [ ] Very blurry photos fail
- [ ] Nearly black images fail
- [ ] Nearly white images fail
- [ ] Tiny images fail
- [ ] Failure reason is human-readable
- [ ] Quality checks run before ONNX inference
- [ ] Quality failures are shown clearly in the Gradio UI
- [ ] Unit tests cover every rejection condition

---

## 2. Harden unsupported-image behavior

The current classifier will always choose one of its 13 known classes.

Implement safer handling for inputs outside the supported domain.

### Required work

- [ ] Add explicit unsupported-image messaging to the UI
- [ ] Treat low-confidence predictions as `uncertain`
- [ ] Treat close top-2 predictions as `ambiguous`
- [ ] Ensure uncertain results do not present disease guidance as definitive
- [ ] Add a visible supported-crops list
- [ ] Add a clear message that unsupported crops may produce unreliable results

### Test cases

Add a manual test set containing:

- [ ] Hand
- [ ] Face/person
- [ ] Soil
- [ ] Paper
- [ ] Indoor object
- [ ] Flower
- [ ] Unsupported plant
- [ ] Multiple mixed plant leaves

### Acceptance criteria

- [ ] App never claims certainty for obviously unsupported inputs
- [ ] UI explains model limitations
- [ ] Application never crashes on unusual images

---

## 3. Improve uncertainty UX

Make the three result states visually and behaviorally distinct.

States:

```text
accepted
ambiguous
uncertain
```

### Accepted

- [ ] Show plant and condition prominently
- [ ] Show confidence
- [ ] Show top-3 predictions
- [ ] Show full knowledge-base guidance

### Ambiguous

- [ ] Clearly state that multiple conditions are plausible
- [ ] Show top-3 predictions prominently
- [ ] Recommend taking another photo
- [ ] Avoid overly strong wording in guidance

### Uncertain

- [ ] Do not present the top class as a diagnosis
- [ ] Show why the result was rejected
- [ ] Provide photo-retake instructions
- [ ] Still allow the user to inspect top-3 predictions if useful

### Acceptance criteria

- [ ] Users can visually distinguish all three states immediately
- [ ] Uncertain outputs never look like successful diagnoses

---

## 4. Add supported-crops and supported-conditions UI

The app currently supports:

### Cassava

- Healthy
- Mosaic Virus
- Green Mottle
- Brown Streak
- Bacterial Blight

### Corn

- Healthy
- Rust
- Northern Leaf Blight
- Gray Leaf Spot

### Pepper

- Healthy
- Bacterial Spot

### Tomato

- Healthy
- Late Blight

### Required work

- [ ] Add a collapsible or compact supported-crops section
- [ ] Derive the list from `models/labels.json`, not duplicated hard-coded UI data
- [ ] Format label names into readable text
- [ ] Mention that unsupported crops are outside the prototype scope

---

## 5. Make the app genuinely offline

Audit the full runtime path.

### Required checks

- [ ] No Hugging Face runtime calls
- [ ] No remote model downloads
- [ ] No OpenAI or other AI APIs
- [ ] No external database
- [ ] No CDN assets
- [ ] No external fonts
- [ ] Gradio public sharing disabled
- [ ] Server bound to `127.0.0.1`
- [ ] Application still starts with networking disabled

### Acceptance test

With Wi-Fi and Ethernet disabled:

```bash
python -m app.main --open-browser
```

Then:

- [ ] App loads
- [ ] Image can be uploaded
- [ ] Prediction completes
- [ ] Guidance loads
- [ ] No network errors appear

Document this test in:

```text
docs/offline-verification.md
```

---

## 6. Improve runtime error handling

Review all runtime-facing code.

### Required cases

- [ ] Missing ONNX model
- [ ] Missing `labels.json`
- [ ] Missing `disease_info.json`
- [ ] Malformed labels JSON
- [ ] Missing knowledge-base entry
- [ ] Unsupported image type
- [ ] Corrupt image
- [ ] ONNX Runtime initialization failure
- [ ] Inference exception
- [ ] Unexpected model output shape

### Acceptance criteria

- [ ] Every failure produces a useful message
- [ ] No raw Python stack trace appears in the normal UI
- [ ] CLI mode still returns non-zero exit status on fatal errors
- [ ] Tests cover important failure paths

---

# P1 — Strongly Recommended

## 7. Add local feedback controls

After a successful or ambiguous result, add:

```text
Was this result useful?

[Correct] [Incorrect] [Not sure]
```

### Suggested implementation

Create:

```text
app/feedback.py
```

Store feedback locally in SQLite or JSONL.

Preferred simple prototype:

```text
data/runtime/feedback.jsonl
```

Each record should contain:

```json
{
  "timestamp": "...",
  "prediction": "tomato___late_blight",
  "confidence": 0.92,
  "top_three": [],
  "status": "accepted",
  "feedback": "correct",
  "correct_label": null
}
```

### Requirements

- [ ] Do not save source images by default
- [ ] Allow optional correct-class selection after `Incorrect`
- [ ] Add export-to-CSV functionality
- [ ] All data remains local
- [ ] UI confirms feedback was saved

---

## 8. Add local prediction logging

Create optional local operational logs.

Suggested:

```text
data/runtime/predictions.jsonl
```

Fields:

- Timestamp
- Predicted label
- Confidence
- Top-three predictions
- Status
- Inference time
- Image-quality metrics
- Feedback, if available

### Requirements

- [ ] Images are not stored by default
- [ ] Logging can be disabled
- [ ] Log write failures do not break inference
- [ ] Runtime directory is ignored by Git

Add to `.gitignore`:

```text
data/runtime/
```

---

## 9. Add tests for the complete inference workflow

Create integration tests covering:

```text
image
↓
quality validation
↓
preprocessing
↓
ONNX inference
↓
thresholding
↓
knowledge-base lookup
↓
UI-ready response
```

### Required tests

- [ ] Valid image → accepted response
- [ ] Low-confidence mock → uncertain response
- [ ] Close predictions → ambiguous response
- [ ] Blurry image → rejected before model inference
- [ ] Dark image → rejected before model inference
- [ ] Missing KB entry → safe fallback
- [ ] All 13 model labels have KB entries
- [ ] Top-three output is sorted descending
- [ ] Confidence values sum approximately to 1
- [ ] Model is loaded once, not per prediction

---

## 10. Add a benchmark command

Create:

```text
app/benchmark.py
```

Run the FP32 ONNX model against a directory of local images.

Report:

- Model loading time
- First inference latency
- Mean latency
- Median latency
- P95 latency
- Minimum/maximum latency
- Images processed
- Process RSS / memory if practical
- ONNX Runtime provider
- Thread count

Example:

```bash
python -m app.benchmark data/test_images
```

Output:

```text
artifacts/local_benchmark.json
```

---

## 11. Add configurable ONNX Runtime threads

Expose thread configuration cleanly.

Support:

```bash
python -m app.main --threads 1
python -m app.main --threads 2
python -m app.main --threads 4
```

### Acceptance criteria

- [ ] Thread count reaches ONNX Runtime session options
- [ ] Default remains reasonable
- [ ] Benchmark can compare thread counts

---

# P1 — UI Polish

## 12. Polish the Gradio interface

Improve hackathon-demo usability.

### Required improvements

- [ ] Strong project title / branding area
- [ ] Short one-line value proposition
- [ ] Clear offline badge
- [ ] Clean image-upload area
- [ ] Strong visual hierarchy for result
- [ ] Confidence shown as percentage
- [ ] Top-three predictions easy to scan
- [ ] Knowledge-base content broken into readable sections
- [ ] Supported-crops section
- [ ] Clear disclaimer
- [ ] Mobile-width layout still usable
- [ ] Avoid excessive technical jargon

### Demo readability

The important result should be understandable from several feet away:

- Plant
- Condition
- Confidence
- Status

---

## 13. Add a restart / analyze-another-image flow

- [ ] Add obvious `Analyze another image` or `Clear` action
- [ ] Reset all previous results
- [ ] Reset feedback state
- [ ] Avoid stale guidance remaining after image removal

---

## 14. Add application metadata

Create a central file such as:

```text
app/version.py
```

Example:

```python
APP_NAME = "Plant Disease Agent"
APP_VERSION = "0.1.0"
MODEL_VERSION = "prototype-fp32-v1"
```

Display the app version in a small footer.

Also include model metadata in runtime result logs.

---

# P1 — Repository Readiness

## 15. Clean the repository structure

Target structure:

```text
plant-disease-agent/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── inference.py
│   ├── preprocessing.py
│   ├── image_quality.py
│   ├── knowledge_base.py
│   ├── feedback.py
│   └── benchmark.py
│
├── training/
│   ├── inspect_dataset.py
│   ├── prepare_dataset.py
│   ├── train.py
│   ├── evaluate.py
│   └── export_onnx.py
│
├── models/
│   ├── labels.json
│   └── plant_disease_fp32.onnx
│
├── data/
│   ├── disease_info.json
│   └── test_images/
│
├── artifacts/
├── tests/
├── docs/
│   └── offline-verification.md
│
├── requirements-app.txt
├── requirements-training.txt
├── README.md
├── checklist.md
├── .gitignore
└── LICENSE
```

### Cleanup tasks

- [ ] Delete abandoned scripts
- [ ] Remove temporary notebooks if not needed
- [ ] Remove duplicate milestone files
- [ ] Remove large training data from repository
- [ ] Remove checkpoints that are not required
- [ ] Remove debug prints
- [ ] Remove unused imports
- [ ] Run formatter
- [ ] Run linter
- [ ] Run all tests

---

## 16. Harden `.gitignore`

Ensure at least:

```gitignore
.venv/
__pycache__/
*.py[cod]

dataset/
checkpoints/

artifacts/prepared_dataset/
artifacts/training/

data/runtime/

.ipynb_checkpoints/
.DS_Store

.env
.env.*
```

Decide intentionally whether the final 5.85 MB ONNX file is committed.

For a hackathon repository, committing the small final model is acceptable if it makes the demo reproducible.

---

## 17. Add developer commands

Make common commands easy to discover.

Optional `Makefile`:

```make
install:
	pip install -r requirements-app.txt

run:
	python -m app.main --open-browser

test:
	pytest -q

benchmark:
	python -m app.benchmark data/test_images
```

Or equivalent scripts if the project should remain cross-platform.

---

## 18. Pin and separate dependencies

Review:

```text
requirements-app.txt
requirements-training.txt
```

### Runtime should NOT require

- PyTorch
- torchvision
- Hugging Face datasets
- scikit-learn
- matplotlib
- training-only ONNX tools

Runtime should contain only what the application needs.

### Acceptance criteria

On a clean environment:

```bash
pip install -r requirements-app.txt
python -m app.main
```

must work without installing the training stack.

---

# P1 — README / Technical Documentation

## 19. Rewrite README for judges and developers

README should include:

- [ ] Project overview
- [ ] Problem statement
- [ ] Solution
- [ ] Why offline inference matters
- [ ] Screenshot/GIF
- [ ] Supported crops and conditions
- [ ] Architecture diagram
- [ ] Model architecture
- [ ] Dataset source
- [ ] Test metrics
- [ ] Model size
- [ ] Installation
- [ ] Quick start
- [ ] Offline verification
- [ ] Training instructions
- [ ] Evaluation instructions
- [ ] Limitations
- [ ] Safety disclaimer
- [ ] Future improvements
- [ ] License

### Quick start must be short

Example:

```bash
git clone <repo>
cd plant-disease-agent

python -m venv .venv
source .venv/bin/activate

pip install -r requirements-app.txt
python -m app.main --open-browser
```

---

## 20. Add architecture diagram

Create a repo-friendly architecture diagram.

Runtime:

```text
Leaf Image
    ↓
Image Quality Validation
    ↓
Resize + Normalize
    ↓
MobileNetV3-Small FP32 ONNX
    ↓
ONNX Runtime CPU
    ↓
Softmax + Top-3
    ↓
Confidence / Ambiguity Checks
    ↓
Local Disease Knowledge Base
    ↓
Offline User Result
```

Training:

```text
Unified Plant Disease Dataset
    ↓
Class Selection
    ↓
Balanced Dataset Preparation
    ↓
MobileNetV3-Small Transfer Learning
    ↓
Evaluation
    ↓
ONNX Export
    ↓
Offline Application
```

Prefer Mermaid in README unless an image asset is needed for the pitch deck.

---

# P2 — Packaging

## 21. Add PyInstaller packaging

Only do this after the normal Python application is stable.

Create:

```text
packaging/
```

Include:

- PyInstaller spec file
- Build script
- Model bundling
- Labels bundling
- Knowledge-base bundling

Prefer directory mode rather than one-file mode for the prototype.

### Required packaged files

```text
PlantDiseaseAgent/
├── executable
├── models/
│   ├── plant_disease_fp32.onnx
│   └── labels.json
└── data/
    └── disease_info.json
```

### Acceptance criteria

On a clean machine/VM:

- [ ] No Python development environment required
- [ ] App starts
- [ ] Model loads
- [ ] Image prediction works
- [ ] Guidance loads
- [ ] No internet required

---

## 22. Add packaging path handling

Application paths must not depend on the current working directory.

Implement a utility such as:

```text
app/paths.py
```

It should resolve:

- Model path
- Labels path
- Knowledge-base path
- Runtime data directory

and work both:

- During normal Python execution
- From a PyInstaller build

---

# P2 — Demo Reliability

## 23. Add demo test images

Keep a small legal/testable set under:

```text
data/test_images/
```

Include, where licensing permits:

- Healthy example
- Clear diseased example
- Ambiguous example
- Poor-quality example
- Unsupported example

Do not commit images without appropriate usage rights.

---

## 24. Add a smoke-test command

Create:

```bash
python -m app.smoke_test
```

It should verify:

- Required files exist
- Labels load
- Knowledge base loads
- All labels have KB entries
- ONNX session initializes
- Model input is correct
- Model output has 13 classes
- One bundled test image can be inferred

Return:

```text
Plant Disease Agent smoke test: PASS
```

and a non-zero exit code on failure.

Run this immediately before the live hackathon demo.

---

## 25. Add startup validation

At application startup:

- [ ] Validate model file exists
- [ ] Validate labels
- [ ] Validate 13-class output
- [ ] Validate KB coverage
- [ ] Show a clean startup failure if invalid

Do not wait until the first user prediction to discover missing artifacts.

---

# P2 — Optional Enhancements

## 26. Add CSV feedback export

- [ ] Export prediction + feedback records
- [ ] Exclude image data
- [ ] User chooses destination
- [ ] CSV opens cleanly in spreadsheet software

---

## 27. Add two-stage classification experiment scaffold

Do not replace the current model before submission.

Only add an experimental branch/module if time remains:

```text
plant classifier
      ↓
plant-specific disease classifier
```

Purpose:

- Reduce impossible cross-plant predictions
- Potentially improve cassava confusion

This is post-prototype work and must not destabilize the working application.

---

## 28. Add unknown/non-leaf detector scaffold

Do not train unless time remains.

Potential future architecture:

```text
leaf/non-leaf detector
        ↓
supported plant classifier
        ↓
disease classifier
```

For the hackathon, quality checks + confidence rejection are sufficient.

---

# Manual Validation Checklist

The coding agent should leave these items ready for a human tester.

## Functional

- [ ] JPG works
- [ ] JPEG works
- [ ] PNG works
- [ ] WebP works
- [ ] Invalid file handled
- [ ] Large image handled
- [ ] Small image rejected
- [ ] Blurry image rejected
- [ ] Dark image rejected
- [ ] Bright image rejected
- [ ] Top-3 shown
- [ ] KB guidance shown
- [ ] Uncertain state shown
- [ ] Ambiguous state shown
- [ ] Clear/reset works

## Offline

- [ ] Start app disconnected from internet
- [ ] Analyze image disconnected from internet
- [ ] No network dependency error

## Stability

- [ ] Run 50+ predictions in one session
- [ ] No obvious memory growth
- [ ] Model is not reloaded for every image
- [ ] UI remains responsive

## Clean-machine

- [ ] Fresh virtual environment
- [ ] Install only `requirements-app.txt`
- [ ] Run application successfully
- [ ] Training dependencies are unnecessary

---

# Definition of Done

The engineering portion of the hackathon submission is complete when:

- [ ] Input-quality validation is implemented
- [ ] Unsupported/uncertain behavior is safe and clear
- [ ] Gradio UI is polished and stable
- [ ] Full workflow works with networking disabled
- [ ] Runtime dependencies are minimal
- [ ] Automated tests pass
- [ ] Smoke test passes
- [ ] README provides a working quick start
- [ ] Architecture is documented
- [ ] Repository contains no secrets or unnecessary datasets
- [ ] Demo test images are prepared
- [ ] Application has been tested in a clean environment
- [ ] Optional PyInstaller package is working, if packaging is included in the submission

---

# Agent Execution Order

Work through the repository in this order:

1. [ ] Inspect the existing codebase before changing APIs
2. [ ] Run existing tests and establish a baseline
3. [ ] Implement `app/image_quality.py`
4. [ ] Integrate quality validation into inference/UI
5. [ ] Harden uncertainty and unsupported-image UX
6. [ ] Add supported-crops UI
7. [ ] Add runtime error handling
8. [ ] Add integration tests
9. [ ] Add local logging/feedback
10. [ ] Add benchmark command
11. [ ] Add smoke test
12. [ ] Clean runtime dependencies
13. [ ] Clean repository structure
14. [ ] Harden `.gitignore`
15. [ ] Polish Gradio UI
16. [ ] Add architecture documentation
17. [ ] Rewrite/update README
18. [ ] Perform offline verification
19. [ ] Perform clean-environment verification
20. [ ] Package with PyInstaller only after everything above is stable

Do not retrain, quantize, or replace the current FP32 model unless explicitly requested. Preserve the working `plant_disease_fp32.onnx` model and current 13-class label mapping.
