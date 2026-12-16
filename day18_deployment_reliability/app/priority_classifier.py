"""Load and use the existing Day 10 ticket priority model."""

from functools import lru_cache
from pathlib import Path

import joblib

MODEL_PATH = Path(__file__).resolve().parents[2] / "ticket_priority_model.joblib"


@lru_cache(maxsize=1)
def load_priority_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Priority model not found: {MODEL_PATH}")

    return joblib.load(MODEL_PATH)


def predict_priority(description: str) -> dict:
    text = description.strip()

    if not text:
        raise ValueError("Complaint description cannot be empty.")

    model = load_priority_model()
    prediction = model.predict([text])[0]
    probabilities = model.predict_proba([text])[0]

    class_probabilities = dict(zip(model.classes_, probabilities))
    confidence = float(class_probabilities[prediction])

    return {
        "priority": str(prediction),
        "confidence": round(confidence, 4),
    }
