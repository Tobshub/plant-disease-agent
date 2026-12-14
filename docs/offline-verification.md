# Offline Verification

This document records the offline audit of the runtime application (`app/`) and
the manual test procedure to confirm the app works with no network access.

## Code-level audit (performed)

- `grep -rniE "requests|urllib|huggingface_hub|openai|http\.client|socket\.|urlopen" app/` — **no matches**. No HTTP client libraries, no Hugging Face Hub calls, no OpenAI/other AI API calls anywhere under `app/`.
- `grep -rniE "https?://|cdn\.|googleapis|fonts\." app/` — **no matches**. No CDN assets, remote fonts, or hardcoded external URLs in the UI code or CSS.
- `app/inference.py` loads the model exclusively from a local `.onnx` file path via `onnxruntime.InferenceSession(..., providers=["CPUExecutionProvider"])`. No remote model download path exists anywhere in the app.
- `app/knowledge_base.py` and `app/feedback.py`/`app/logging_utils.py` read/write only local JSON/JSONL files under `data/` — no external database.
- `app/main.py::main()` launches Gradio with `server_name="127.0.0.1"`, `share=False` — the server only binds to loopback and never requests a public Gradio share tunnel.

## Manual test procedure (to run before the live demo)

Run this on the actual demo machine, since networking cannot be disabled from within this development session:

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
