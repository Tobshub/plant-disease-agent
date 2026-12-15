# Synthetic test images

These PNG files were generated in this repository. They are not photographs of
real crops, and they are not samples from the training dataset.

| File | Purpose |
| --- | --- |
| `clear.png` | In-focus noise that passes the image-quality checks and can be inferred |
| `blurry.png` | Smooth gradient rejected as blur |
| `dark.png` | Near-black frame rejected as too dark |
| `bright.png` | Near-white frame rejected as washed out |
| `tiny.png` | 24×24 frame rejected as too small |
| `uncertain_split.png` | Two-tone frame that passes quality checks. `uncertain` on the original 13-class model; the 24-class model accepts it as potato healthy (a known failure recorded in `tests/test_integration.py`) |

`python -m app.smoke_test` infers `clear.png`. `make benchmark` can time the
whole directory.

Real healthy, diseased, ambiguous, and unsupported examples are not committed.
Those need photos with confirmed usage rights and a human check, so they stay
on the manual validation list in `checklist.md`.
