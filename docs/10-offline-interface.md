# Phase 10: Offline Interface

## Recommended first UI

Use Gradio for the first prototype, bound only to localhost.

Alternative: Tkinter.

## Needs

- inference module;
- preprocessing module;
- knowledge-base module;
- ONNX model;
- labels;
- disease information.

## Required UI elements

- image upload and preview;
- Analyze button;
- plant and condition;
- confidence;
- top-three predictions;
- accepted, ambiguous, or uncertain state;
- symptoms;
- recommended next steps;
- disclaimer;
- offline indicator;
- feedback controls.

## Gradio launch

```python
demo.launch(
    server_name="127.0.0.1",
    share=False,
)
```

Construct the app with `analytics_enabled=False` and set
`GRADIO_ANALYTICS_ENABLED=False` before Gradio is imported. Use system fonts
rather than a Google font stylesheet.

Do not use public sharing, remote assets, analytics, API keys, or runtime downloads.

## Input-quality checks

Reject or warn for:

- invalid image;
- extremely small image;
- nearly black or white image;
- very low contrast;
- excessive blur.

## Offline test

1. Disconnect Wi-Fi.
2. Disable Ethernet.
3. Restart the machine.
4. Launch the app.
5. Analyze several images.
6. Confirm no network errors or missing assets.

## Creates

```text
app/main.py
app/ui/
tests/test_ui_helpers.py
```

## Handoff

The UI proceeds to packaging and field testing.
