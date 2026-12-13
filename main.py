
from pathlib import Path
import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
MODEL_PATH = BASE_DIR / "lead_scoring_model.pkl"

# Check required files
if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

if not STATIC_DIR.exists():
    raise FileNotFoundError(f"Static folder not found: {STATIC_DIR}")

# Load ML model
model = joblib.load(MODEL_PATH)

FEATURES = list(model.feature_names_in_)

app = FastAPI(
    title="LeadScore AI",
    description="Lead conversion prediction API"
)

app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)


class PredictionRequest(BaseModel):
    features: dict[str, float]


@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "home.html")


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "model": type(model).__name__,
        "feature_count": len(FEATURES)
    }


@app.get("/predictor")
def predictor():
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/predict")
def predict(request: PredictionRequest):

    missing = [f for f in FEATURES if f not in request.features]
    extra = [f for f in request.features if f not in FEATURES]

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
            f: float(request.features[f])
            for f in FEATURES
        }

        X = pd.DataFrame([row], columns=FEATURES)

        prediction = int(model.predict(X)[0])

        probabilities = model.predict_proba(X)[0]

        classes = [int(c) for c in model.classes_]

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
