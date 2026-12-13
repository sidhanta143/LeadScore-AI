
from pathlib import Path

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel


# -----------------------------
# Paths
# -----------------------------

BASE_DIR = Path(__file__).resolve().parent

STATIC_DIR = BASE_DIR / "lead_scoring_wevapp" / "static"
MODEL_PATH = BASE_DIR / "lead_scoring_model.pkl"


# -----------------------------
# Check required files
# -----------------------------

if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

if not STATIC_DIR.exists():
    raise FileNotFoundError(f"Static folder not found: {STATIC_DIR}")

if not (STATIC_DIR / "index.html").exists():
    raise FileNotFoundError("index.html not found inside static folder")


# -----------------------------
# Load ML Model
# -----------------------------

model = joblib.load(MODEL_PATH)

FEATURES = list(model.feature_names_in_)


# -----------------------------
# FastAPI Application
# -----------------------------

app = FastAPI(
    title="LeadScore AI",
    description="AI-powered Lead Conversion Prediction",
    version="1.0.0"
)


# Serve CSS and JavaScript
app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)


# -----------------------------
# Request Schema
# -----------------------------

class PredictionRequest(BaseModel):
    features: dict[str, float]


# -----------------------------
# Home Page
# -----------------------------

@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


# -----------------------------
# Health Check
# -----------------------------

@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "model": type(model).__name__,
        "feature_count": len(FEATURES)
    }


# -----------------------------
# Predictor Page
# -----------------------------

@app.get("/predictor")
def predictor():
    return FileResponse(STATIC_DIR / "index.html")


# -----------------------------
# Prediction API
# -----------------------------

@app.post("/api/predict")
def predict(request: PredictionRequest):

    missing = [
        feature for feature in FEATURES
        if feature not in request.features
    ]

    extra = [
        feature for feature in request.features
        if feature not in FEATURES
    ]

    if missing or extra:
        raise HTTPException(
            status_code=422,
            detail={
                "missing_features": missing,
                "unexpected_features": extra
            }
        )

    try:
        row = {
            feature: float(request.features[feature])
            for feature in FEATURES
        }

        X = pd.DataFrame(
            [row],
            columns=FEATURES
        )

        prediction = int(model.predict(X)[0])

        probabilities = model.predict_proba(X)[0]

        classes = [
            int(c) for c in model.classes_
        ]

        probability_map = {
            str(c): float(p)
            for c, p in zip(classes, probabilities)
        }

        conversion_probability = (
            probability_map.get("1", 0.0) * 100
        )

        return {
            "prediction": prediction,
            "label": (
                "Likely to convert"
                if prediction == 1
                else "Unlikely to convert"
            ),
            "conversion_probability": round(
                conversion_probability, 2
            ),
            "class_probabilities": probability_map
        }

    except (TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid feature value: {exc}"
        )
