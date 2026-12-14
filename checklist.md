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

- [x] Reject unreadable/corrupt images
- [x] Reject extremely small images
- [x] Detect excessive blur
- [x] Detect images that are almost completely dark
- [x] Detect images that are almost completely bright
- [x] Detect extremely low-contrast images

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
  - Open: needs a phone photo and a person. Clear Wikimedia leaves of corn, pepper, and tomato were accepted by the real model. The cassava leaf was uncertain, and it was not quality-rejected. See `docs/licensed_photo_results.md`.
- [x] Very blurry photos fail
- [x] Nearly black images fail
- [x] Nearly white images fail
- [x] Tiny images fail
- [x] Failure reason is human-readable
- [x] Quality checks run before ONNX inference
- [x] Quality failures are shown clearly in the Gradio UI
- [x] Unit tests cover every rejection condition

---

## 2. Harden unsupported-image behavior

The current classifier will always choose one of its 13 known classes.

Implement safer handling for inputs outside the supported domain.

### Required work

- [x] Add explicit unsupported-image messaging to the UI
- [x] Treat low-confidence predictions as `uncertain`
- [x] Treat close top-2 predictions as `ambiguous`
- [x] Ensure uncertain results do not present disease guidance as definitive
- [x] Add a visible supported-crops list
- [x] Add a clear message that unsupported crops may produce unreliable results

### Test cases

Add a manual test set containing:

- [x] Hand
- [x] Face/person
- [x] Soil
- [x] Paper
- [x] Indoor object
- [x] Flower
- [x] Unsupported plant
- [x] Multiple mixed plant leaves

These are Wikimedia Commons photographs, not phone shots. Sources, authors, and licenses are in `data/test_images/licensed/SOURCES.md`. Pipeline results are in `docs/licensed_photo_results.md`. Hand, face, soil, paper, and the office chair were rejected before inference. The rose was uncertain. Banana, spinach, and the mixed pepper bed were still accepted.

### Acceptance criteria

- [ ] App never claims certainty for obviously unsupported inputs
  - Open. A green-leaf check now rejects soil, paper, skin, and fruit before inference. Banana was still accepted as corn healthy, spinach as pepper healthy, and a mixed pepper bed as pepper bacterial spot. See `docs/licensed_photo_results.md`.
- [x] UI explains model limitations
- [x] Application never crashes on unusual images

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

- [x] Show plant and condition prominently
- [x] Show confidence
- [x] Show top-3 predictions
- [x] Show full knowledge-base guidance

### Ambiguous

- [x] Clearly state that multiple conditions are plausible
- [x] Show top-3 predictions prominently
- [x] Recommend taking another photo
- [x] Avoid overly strong wording in guidance

### Uncertain

- [x] Do not present the top class as a diagnosis
- [x] Show why the result was rejected
- [x] Provide photo-retake instructions
- [x] Still allow the user to inspect top-3 predictions if useful

### Acceptance criteria

- [x] Users can visually distinguish all three states immediately
- [x] Uncertain outputs never look like successful diagnoses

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

- [x] Add a collapsible or compact supported-crops section
- [x] Derive the list from `models/labels.json`, not duplicated hard-coded UI data
- [x] Format label names into readable text
- [x] Mention that unsupported crops are outside the prototype scope

---

## 5. Make the app genuinely offline

Audit the full runtime path.

### Required checks

- [x] No Hugging Face runtime calls
- [x] No remote model downloads
- [x] No OpenAI or other AI APIs
- [x] No external database
- [x] No CDN assets
- [x] No external fonts
- [x] Gradio public sharing disabled
- [x] Server bound to `127.0.0.1`
- [ ] Application still starts with networking disabled
  - Open: `unshare -n` is not permitted in this environment, so a fully disconnected process start was not run. Code audit, analytics disabled, and loopback-only launch are recorded in `docs/offline-verification.md`.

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

Open: this is a human test with Wi-Fi and Ethernet disabled. It was not run here.

Document this test in:

```text
docs/offline-verification.md
```

---

## 6. Improve runtime error handling

Review all runtime-facing code.

### Required cases

- [x] Missing ONNX model
- [x] Missing `labels.json`
- [x] Missing `disease_info.json`
- [x] Malformed labels JSON
- [x] Missing knowledge-base entry
- [x] Unsupported image type
- [x] Corrupt image
- [x] ONNX Runtime initialization failure
- [x] Inference exception
- [x] Unexpected model output shape

### Acceptance criteria

- [x] Every failure produces a useful message
- [x] No raw Python stack trace appears in the normal UI
- [x] CLI mode still returns non-zero exit status on fatal errors
- [x] Tests cover important failure paths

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

- [x] Do not save source images by default
- [x] Allow optional correct-class selection after `Incorrect`
- [x] Add export-to-CSV functionality
- [x] All data remains local
- [x] UI confirms feedback was saved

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

- [x] Images are not stored by default
- [x] Logging can be disabled
- [x] Log write failures do not break inference
- [x] Runtime directory is ignored by Git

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

- [x] Valid image → accepted response
- [x] Low-confidence mock → uncertain response
- [x] Close predictions → ambiguous response
- [x] Blurry image → rejected before model inference
- [x] Dark image → rejected before model inference
- [x] Missing KB entry → safe fallback
- [x] All 13 model labels have KB entries
- [x] Top-three output is sorted descending
- [x] Confidence values sum approximately to 1
- [x] Model is loaded once, not per prediction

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

- [x] Thread count reaches ONNX Runtime session options
- [x] Default remains reasonable
- [x] Benchmark can compare thread counts

---

# P1 — UI Polish

## 12. Polish the Gradio interface

Improve hackathon-demo usability.

### Required improvements

- [x] Strong project title / branding area
- [x] Short one-line value proposition
- [x] Clear offline badge
- [x] Clean image-upload area
- [x] Strong visual hierarchy for result
- [x] Confidence shown as percentage
- [x] Top-three predictions easy to scan
- [x] Knowledge-base content broken into readable sections
- [x] Supported-crops section
- [x] Clear disclaimer
- [x] Mobile-width layout still usable
- [x] Avoid excessive technical jargon

### Demo readability

The important result should be understandable from several feet away:

- Plant
- Condition
- Confidence
- Status

---

## 13. Add a restart / analyze-another-image flow

- [x] Add obvious `Analyze another image` or `Clear` action
- [x] Reset all previous results
- [x] Reset feedback state
- [x] Avoid stale guidance remaining after image removal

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

- [x] Delete abandoned scripts
  - None were in the tree.
- [x] Remove temporary notebooks if not needed
  - None were in the tree.
- [x] Remove duplicate milestone files
  - None were in the tree. The README clone path no longer says `plant-disease-agent-milestone-1`.
- [x] Remove large training data from repository
  - No dataset checkout is committed.
- [x] Remove checkpoints that are not required
  - No checkpoints are committed. `*.pt`, `*.pth`, and `checkpoints/` stay ignored.
- [x] Remove debug prints
  - App modules have no debug prints. Training scripts still print their CLI summaries.
- [x] Remove unused imports
- [x] Run formatter
  - `ruff format` on `app/`, `tests/`, and `experimental/`.
- [x] Run linter
  - `ruff check app tests experimental --select F,E9,I` is clean. Pre-existing `TRY004` and `UP017` findings were left so validation errors stay `ValueError` and timestamps keep `timezone.utc`.
- [x] Run all tests
  - 84 passed. `python -m app.smoke_test` passed.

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

- [x] Project overview
- [x] Problem statement
- [x] Solution
- [x] Why offline inference matters
- [x] Screenshot/GIF
- [x] Supported crops and conditions
- [x] Architecture diagram
- [x] Model architecture
- [x] Dataset source
- [x] Test metrics
- [x] Model size
- [x] Installation
- [x] Quick start
- [x] Offline verification
- [x] Training instructions
- [x] Evaluation instructions
- [x] Limitations
- [x] Safety disclaimer
- [x] Future improvements
- [ ] License
  - Open: no license has been chosen. README still says that. Do not invent one.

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

Open: `packaging/PlantDiseaseAgent.spec` and `packaging/build.sh` exist, and `app/paths.py` resolves bundle paths, but the package was not built or run on a clean machine.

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

- [ ] Healthy example
- [ ] Clear diseased example
- [ ] Ambiguous example
- [ ] Poor-quality example
  - Synthetic `blurry.png`, `dark.png`, `bright.png`, and `tiny.png` are committed. A real leaf photo is not.
- [ ] Unsupported example
  - `uncertain_split.png` is a synthetic non-leaf the committed model currently marks uncertain. It is not a photo of an unsupported crop.

Open: real healthy, diseased, ambiguous, and unsupported photos were not committed. Usage rights were not established, and synthetic search did not find a frame the committed model marks ambiguous.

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

- [x] Validate model file exists
- [x] Validate labels
- [x] Validate 13-class output
- [x] Validate KB coverage
- [x] Show a clean startup failure if invalid

Do not wait until the first user prediction to discover missing artifacts.

---

# P2 — Optional Enhancements

## 26. Add CSV feedback export

- [x] Export prediction + feedback records
- [x] Exclude image data
- [x] User chooses destination
  - The UI writes `data/runtime/feedback.csv` and offers that file as a browser download.
- [x] CSV opens cleanly in spreadsheet software
  - `tests/test_feedback.py` writes the file with the csv module and reads the rows back.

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

The section 2 photo set is now Wikimedia Commons images, not phone shots, and the pipeline results are in `docs/licensed_photo_results.md`. Boxes that need a person, a phone, a disconnected network, or a clean machine stay open. A fresh virtualenv with only `requirements-app.txt` did pass `python -m app.smoke_test` on this machine.

## Functional

- [ ] JPG works
- [ ] JPEG works
- [ ] PNG works
- [ ] WebP works
- [ ] Invalid file handled
- [ ] Large image handled
- [x] Small image rejected
  - All 21 Commons photos, saved at 40×40, were rejected. Not a phone test.
- [x] Blurry image rejected
  - Gaussian radii 3, 8, and 16 rejected all 21 originals. Some motion-blur copies still passed. Not a phone test.
- [x] Dark image rejected
  - Brightness scaled to 18% rejected all 21 originals. Not a phone test.
- [ ] Bright image rejected
  - A 2.4× exposure was rejected for 11 of 21 photos. The rest stayed under the brightness cutoff.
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

- [x] Input-quality validation is implemented
- [ ] Unsupported/uncertain behavior is safe and clear
  - Open. Uncertain results are distinct from accepted ones, and non-green frames are rejected. Sharp green leaves of untrained plants can still be accepted. See section 2 and `docs/licensed_photo_results.md`.
- [x] Gradio UI is polished and stable
- [ ] Full workflow works with networking disabled
  - Open: needs the disconnected-network procedure in section 5. `unshare -n` was not permitted here.
- [x] Runtime dependencies are minimal
- [x] Automated tests pass
- [x] Smoke test passes
- [x] README provides a working quick start
- [x] Architecture is documented
- [x] Repository contains no secrets or unnecessary datasets
- [ ] Demo test images are prepared
  - Open: synthetic quality and uncertainty fixtures are committed. Real healthy, diseased, ambiguous, and unsupported photos are not. See section 23.
- [ ] Application has been tested in a clean environment
  - Open for a clean machine. A new virtualenv with only `requirements-app.txt` passed the smoke test on this machine.
- [ ] Optional PyInstaller package is working, if packaging is included in the submission
  - Open: spec and path handling exist. The bundle was not built.

---

# Agent Execution Order

Work through the repository in this order:

1. [x] Inspect the existing codebase before changing APIs
2. [x] Run existing tests and establish a baseline
3. [x] Implement `app/image_quality.py`
4. [x] Integrate quality validation into inference/UI
5. [x] Harden uncertainty and unsupported-image UX
6. [x] Add supported-crops UI
7. [x] Add runtime error handling
8. [x] Add integration tests
9. [x] Add local logging/feedback
10. [x] Add benchmark command
11. [x] Add smoke test
12. [x] Clean runtime dependencies
13. [x] Clean repository structure
14. [x] Harden `.gitignore`
15. [x] Polish Gradio UI
16. [x] Add architecture documentation
17. [x] Rewrite/update README
18. [ ] Perform offline verification
    - Code audit and loopback UI checks are done. The disconnected-network run in section 5 is still open.
19. [ ] Perform clean-environment verification
    - A fresh virtualenv passed the smoke test. The clean-machine list is still open.
20. [ ] Package with PyInstaller only after everything above is stable
    - Spec and `app/paths.py` are in place. The bundle was not built or tested.

Do not retrain, quantize, or replace the current FP32 model unless explicitly requested. Preserve the working `plant_disease_fp32.onnx` model and current 13-class label mapping.
