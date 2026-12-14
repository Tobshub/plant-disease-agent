from __future__ import annotations

import argparse
import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from app.preprocessing import ImageInput, preprocess_image


@dataclass(frozen=True)
class Thresholds:
    minimum_confidence: float = 0.65
    minimum_margin: float = 0.15

    def validate(self) -> None:
        for name, value in (
            ("minimum_confidence", self.minimum_confidence),
            ("minimum_margin", self.minimum_margin),
        ):
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between 0 and 1")


def softmax(logits: np.ndarray) -> np.ndarray:
    logits = np.asarray(logits, dtype=np.float32)
    shifted = logits - np.max(logits, axis=-1, keepdims=True)
    exp = np.exp(shifted)
    return exp / np.sum(exp, axis=-1, keepdims=True)


def split_label(label: str) -> tuple[str, str]:
    if "___" not in label:
        return label.replace("_", " ").title(), "Unknown"
    plant, condition = label.split("___", 1)
    return plant.replace("_", " ").title(), condition.replace("_", " ").title()


class PlantDiseaseClassifier:
    def __init__(
        self,
        model_path: str | Path,
        labels_path: str | Path,
        *,
        image_size: int = 224,
        thresholds: Thresholds | None = None,
        intra_op_threads: int | None = None,
        knowledge_base_path: str | Path | None = None,
    ) -> None:
        self.model_path = Path(model_path)
        self.labels_path = Path(labels_path)
        self.image_size = int(image_size)
        self.thresholds = thresholds or Thresholds()
        self.thresholds.validate()
        self.knowledge_base = None

        if not self.model_path.exists():
            raise FileNotFoundError(f"ONNX model not found: {self.model_path}")
        if not self.labels_path.exists():
            raise FileNotFoundError(f"Labels file not found: {self.labels_path}")

        with self.labels_path.open() as file:
            labels_data = json.load(file)
        self.classes = labels_data.get("classes")
        if not isinstance(self.classes, list) or not self.classes:
            raise ValueError("Labels file must contain a non-empty 'classes' array")

        import onnxruntime as ort

        options = ort.SessionOptions()
        options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        if intra_op_threads is not None:
            if intra_op_threads < 1:
                raise ValueError("intra_op_threads must be at least 1")
            options.intra_op_num_threads = intra_op_threads

        try:
            self.session = ort.InferenceSession(
                str(self.model_path),
                sess_options=options,
                providers=["CPUExecutionProvider"],
            )
        except Exception as exc:
            raise RuntimeError(f"Failed to initialize ONNX Runtime session: {exc}") from exc
        self.input_name = self.session.get_inputs()[0].name
        self.output_name = self.session.get_outputs()[0].name

        if knowledge_base_path is not None:
            from app.knowledge_base import KnowledgeBase

            self.knowledge_base = KnowledgeBase(
                knowledge_base_path, expected_labels=self.classes
            )

        output_shape = self.session.get_outputs()[0].shape
        if output_shape[-1] not in (None, len(self.classes)):
            raise ValueError(
                f"Model outputs {output_shape[-1]} classes but labels define {len(self.classes)}"
            )

    def predict(self, image: ImageInput, top_k: int = 3) -> dict[str, Any]:
        if top_k < 1:
            raise ValueError("top_k must be at least 1")
        top_k = min(top_k, len(self.classes))

        tensor = preprocess_image(image, self.image_size)
        started = time.perf_counter()
        try:
            logits = self.session.run([self.output_name], {self.input_name: tensor})[0]
        except Exception as exc:
            raise RuntimeError(f"ONNX Runtime inference failed: {exc}") from exc
        inference_ms = (time.perf_counter() - started) * 1000.0

        if logits.ndim != 2 or logits.shape[-1] != len(self.classes):
            raise ValueError(
                f"Unexpected model output shape {logits.shape}; expected (*, {len(self.classes)})"
            )

        probabilities = softmax(logits)[0]
        ranked_ids = np.argsort(probabilities)[::-1][:top_k]
        predictions: list[dict[str, Any]] = []
        for class_id in ranked_ids.tolist():
            label = self.classes[class_id]
            plant, condition = split_label(label)
            predictions.append(
                {
                    "class_id": int(class_id),
                    "label": label,
                    "plant": plant,
                    "condition": condition,
                    "confidence": float(probabilities[class_id]),
                }
            )

        top = predictions[0]
        second_confidence = predictions[1]["confidence"] if len(predictions) > 1 else 0.0
        margin = top["confidence"] - second_confidence

        if top["confidence"] < self.thresholds.minimum_confidence:
            status = "uncertain"
        elif margin < self.thresholds.minimum_margin:
            status = "ambiguous"
        else:
            status = "accepted"

        result = {
            "status": status,
            "plant": top["plant"],
            "condition": top["condition"],
            "confidence": top["confidence"],
            "top_two_margin": float(margin),
            "predictions": predictions,
            "inference_ms": float(inference_ms),
            "model": self.model_path.name,
        }
        if self.knowledge_base is not None:
            result["guidance"] = self.knowledge_base.get(top["label"])
        return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run offline ONNX plant-disease inference.")
    parser.add_argument("image", type=Path)
    parser.add_argument(
        "--model",
        type=Path,
        default=Path("models/plant_disease_fp32.onnx"),
    )
    parser.add_argument(
        "--labels",
        type=Path,
        default=Path("models/labels.json"),
    )
    parser.add_argument("--minimum-confidence", type=float, default=0.65)
    parser.add_argument("--minimum-margin", type=float, default=0.15)
    parser.add_argument("--threads", type=int, default=None)
    parser.add_argument(
        "--knowledge-base",
        type=Path,
        default=Path("data/disease_info.json"),
        help="Offline guidance JSON. Pass a missing path only if guidance is not required.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    classifier = PlantDiseaseClassifier(
        args.model,
        args.labels,
        thresholds=Thresholds(args.minimum_confidence, args.minimum_margin),
        intra_op_threads=args.threads,
        knowledge_base_path=args.knowledge_base,
    )
    print(json.dumps(classifier.predict(args.image), indent=2))


if __name__ == "__main__":
    main()
