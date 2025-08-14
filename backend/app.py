# backend/app.py
from fastapi import FastAPI
from pydantic import BaseModel, Field
import joblib
import os
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_PATH = os.path.join("models", "branch_model.pkl")
model = joblib.load(MODEL_PATH)

app = FastAPI(title="Branch Recommendation API")

# Allow frontend access (Vite 5173 + fallback 3000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request schema
class PredictRequest(BaseModel):
    gender: str = Field(..., alias="Gender")
    category: str = Field(..., alias="Category")
    cet_percentile: float = Field(..., alias="CET_percentile")
    jee_percentile: float = Field(..., alias="JEE_percentile")

# Tier → branch mapping
TIER_TO_BRANCHES = {
    "High": ["Computer Science", "Information Technology", "AIDS"],
    "Mid": ["EXTC", "Mechatronics"],
    "Low": ["Civil", "Mechanical", "Electronics", "Design"]
}

# Numeric -> string mapping (if model outputs integers)
TIER_MAPPING = {0: "Low", 1: "Mid", 2: "High"}


def normalize_prediction(raw_pred):
    """
    Convert model raw_pred to a string tier: "High"/"Mid"/"Low" or "Unknown".
    Handles numpy scalars, bytes, arrays, ints, floats, and string labels.
    """
    # If it's an array-like (e.g., np.array([...]) or list), get first element
    if isinstance(raw_pred, (list, tuple, np.ndarray)):
        try:
            raw_pred = raw_pred[0]
        except Exception:
            raw_pred = raw_pred

    # If numpy scalar -> convert to Python scalar
    try:
        if isinstance(raw_pred, np.generic):
            raw_pred = raw_pred.item()
    except Exception:
        pass

    # If bytes -> decode
    if isinstance(raw_pred, (bytes, bytearray)):
        try:
            raw_pred = raw_pred.decode()
        except Exception:
            raw_pred = str(raw_pred)

    # If float but whole number -> cast to int
    if isinstance(raw_pred, float) and raw_pred.is_integer():
        raw_pred = int(raw_pred)

    # If it's numeric (int-like), first try TIER_MAPPING
    if isinstance(raw_pred, (int, np.integer)):
        pred = TIER_MAPPING.get(int(raw_pred))
        if pred:
            return pred
        # if model has classes_ and numeric is actually index into classes_, try that:
        try:
            if hasattr(model, "classes_"):
                classes = list(model.classes_)
                if 0 <= int(raw_pred) < len(classes):
                    mapped = classes[int(raw_pred)]
                    return str(mapped)
        except Exception:
            pass
        return "Unknown"

    # If it is already a string, normalize common variants
    if isinstance(raw_pred, str):
        s = raw_pred.strip()
        s_low = s.lower()
        if s_low in ("high", "hi", "h"):
            return "High"
        if s_low in ("mid", "medium", "m"):
            return "Mid"
        if s_low in ("low", "l"):
            return "Low"
        # if it already matches one of our keys, use it
        if s in TIER_TO_BRANCHES:
            return s
        # maybe it's something like "['High']" or "array(['High'],dtype=object)" -> try to extract
        # fallback: return cleaned string
        return s

    # Otherwise unknown
    return "Unknown"


@app.post("/predict")
def predict(req: PredictRequest):
    # Compute preferred score
    preferred = max(req.cet_percentile, req.jee_percentile)

    # Prepare model input (must match the pipeline you trained)
    X = pd.DataFrame([{
        "Preferred_Score": preferred,
        "Gender": req.gender,
        "Category": req.category
    }])

    # Get raw prediction from model
    try:
        raw_pred = model.predict(X)[0]
    except Exception as e:
        logger.exception("Model predict failed")
        return {"error": "model prediction failed", "details": str(e)}

    logger.info(f"DEBUG raw_pred (type={type(raw_pred)}): {raw_pred}")

    # Normalize to tier string
    pred_tier = normalize_prediction(raw_pred)
    logger.info(f"Normalized tier: {pred_tier}")

    # Map to branches
    recommended_branches = TIER_TO_BRANCHES.get(pred_tier, [])

    # Probability handling (optional)
    proba = None
    try:
        proba = model.predict_proba(X).tolist()[0]
    except Exception:
        proba = None

    return {
        "tier": pred_tier,
        "recommended_branches": recommended_branches,
        "preferred_score": preferred,
        "probabilities": proba
    }
