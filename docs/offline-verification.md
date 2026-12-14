# Offline Verification

This document records the offline audit of the runtime application (`app/`) and
the manual test procedure to confirm the app works with no network access.

## Code-level audit (performed)

- `grep -rniE "requests|urllib|huggingface_hub|openai|http\.client|socket\.|urlopen" app/` — **no matches**. No HTTP client libraries, no Hugging Face Hub calls, no OpenAI/other AI API calls anywhere under `app/`.
- `grep -rniE "https?://|cdn\.|googleapis|fonts\." app/` — **no matches**. No CDN assets, remote fonts, or hardcoded external URLs in the UI code or CSS.
- `app/inference.py` loads the model exclusively from a local `.onnx` file path via `onnxruntime.InferenceSession(..., providers=["CPUExecutionProvider"])`. No remote model download path exists anywhere in the app.
- `app/knowledge_base.py` and `app/feedback.py`/`app/logging_utils.py` read/write only local JSON/JSONL files under `data/` — no external database.
- `app/main.py` sets `GRADIO_ANALYTICS_ENABLED=False` and `HF_HUB_DISABLE_TELEMETRY=1` before importing Gradio, and builds the Blocks app with `analytics_enabled=False`. That disables Gradio's version check against `api.gradio.app` and Hugging Face telemetry.
- The theme uses system font stacks (`ui-sans-serif`, `system-ui`, `sans-serif`) and does not attach a Google Fonts stylesheet.
- `app/main.py::main()` launches Gradio with `server_name="127.0.0.1"`, `share=False`. The server binds to loopback and does not request a public Gradio share tunnel.
- Model, label, knowledge-base, and runtime-log paths come from `app/paths.py`, which resolves them from the repository (or a PyInstaller bundle) rather than the process working directory.

## Automated checks on this machine (2026-12-14)

- `tests/test_ui.py` checks that launch settings use `127.0.0.1` and `share=False`, that the theme attaches no remote font stylesheet, and that the Blocks config does not name Gradio's remote example files.
- A live server on this machine answered only on `127.0.0.1:7860` and printed that a public link requires `share=True`.
- Browser checks of that server covered an accepted result, an uncertain "Not a diagnosis" result, a dark-image quality rejection, "Analyze another image", the supported-crops list, and a 390px-wide layout.
- A new virtualenv with only `requirements-app.txt` ran `python -m app.smoke_test` successfully. PyTorch, torchvision, scikit-learn, matplotlib, and datasets were not installed there.
- Disabling the machine's network namespace was not permitted here (`unshare -n` returned "Operation not permitted"), so the disconnected-Wi-Fi procedure below is still open.

Gradio's shipped frontend bundle contains example-file URL strings. The running app config does not point the image or file controls at those URLs, and the theme does not load a font CDN.

## Manual test procedure (to run before the live demo)

Run this on the actual demo machine. Networking could not be disabled from the development session:

1. Disable Wi-Fi and unplug Ethernet.
2. From the repo root, with `requirements-app.txt` installed in a venv:
   ```bash
   python -m app.main --open-browser
   ```
3. Confirm:
   - [ ] The app window/browser tab loads with no errors.
   - [ ] An image can be uploaded (or captured via webcam).
   - [ ] Clicking "Analyze leaf" completes and returns a result.
   - [ ] Knowledge-base guidance renders under the result.
   - [ ] No network-error banners or console errors appear in the browser dev tools.
4. Re-enable networking afterward.

If all boxes are checked, the app is confirmed to run fully offline.
