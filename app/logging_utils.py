from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.paths import predictions_path

DEFAULT_PREDICTIONS_PATH = predictions_path()


def log_prediction(
    result: dict[str, Any],
    *,
    quality_metrics: dict[str, float] | None = None,
    feedback: str | None = None,
    enabled: bool = True,
    path: str | Path = DEFAULT_PREDICTIONS_PATH,
) -> None:
    if not enabled:
        return

    from app.version import APP_VERSION, MODEL_VERSION

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "app_version": APP_VERSION,
        "model_version": MODEL_VERSION,
        "predicted_label": (result.get("predictions") or [{}])[0].get("label"),
        "confidence": result.get("confidence"),
        "top_three": [p["label"] for p in result.get("predictions", [])],
        "status": result.get("status"),
        "inference_ms": result.get("inference_ms"),
        "image_quality_metrics": quality_metrics or {},
        "feedback": feedback,
    }

    try:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8") as file:
            file.write(json.dumps(record) + "\n")
    except OSError as exc:
        print(f"Warning: failed to write prediction log: {exc}", file=sys.stderr)
