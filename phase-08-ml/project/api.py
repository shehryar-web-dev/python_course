"""
Phase 8 Project — FastAPI Spam Classifier Endpoint

Loads the saved spam model and exposes it via REST API.

Steps:
  1. Run the classifier first: python spam_classifier.py
  2. Start the API: uvicorn api:app --reload
  3. Test at: http://localhost:8000/docs

Endpoints:
  POST /predict      — classify a single message
  POST /predict/batch — classify multiple messages
  GET  /health       — health check with model info
"""
import os
import time
from contextlib import asynccontextmanager
from typing import Optional
import joblib
import numpy as np
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

MODEL_PATH = "spam_model.pkl"

# Global model state (loaded at startup)
model_state: dict = {"pipeline": None, "loaded_at": None}


# ── Lifespan — load model at startup ─────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    if not os.path.exists(MODEL_PATH):
        raise RuntimeError(
            f"Model not found at {MODEL_PATH}. "
            "Run 'python spam_classifier.py' first."
        )
    model_state["pipeline"] = joblib.load(MODEL_PATH)
    model_state["loaded_at"] = time.time()
    print(f"Spam model loaded from {MODEL_PATH}")
    yield
    model_state["pipeline"] = None
    print("Model unloaded")


app = FastAPI(
    title="Spam Classifier API",
    description="ML-powered spam detection via TF-IDF + Logistic Regression",
    version="1.0.0",
    lifespan=lifespan,
)


# ── Schemas ───────────────────────────────────────────────────
class PredictRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=10_000, description="Message text to classify")


class PredictResponse(BaseModel):
    text: str
    prediction: str      # "spam" or "ham"
    label: int           # 1=spam, 0=ham
    confidence: Optional[float] = None  # None for LinearSVC (no proba)


class BatchPredictRequest(BaseModel):
    texts: list[str] = Field(..., min_length=1, max_length=100)


class BatchPredictResponse(BaseModel):
    results: list[PredictResponse]
    total: int
    spam_count: int
    ham_count: int


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    model_path: str
    uptime_seconds: float


# ── Helper ────────────────────────────────────────────────────
def predict_one(text: str) -> PredictResponse:
    pipeline = model_state["pipeline"]
    label = int(pipeline.predict([text])[0])

    # LinearSVC doesn't have predict_proba; LR does
    confidence = None
    if hasattr(pipeline.named_steps["model"], "predict_proba"):
        proba = pipeline.predict_proba([text])[0]
        confidence = round(float(max(proba)), 4)

    return PredictResponse(
        text=text,
        prediction="spam" if label == 1 else "ham",
        label=label,
        confidence=confidence,
    )


# ── Endpoints ─────────────────────────────────────────────────
@app.get("/health", response_model=HealthResponse, tags=["meta"])
def health():
    loaded_at = model_state["loaded_at"]
    return HealthResponse(
        status="ok",
        model_loaded=model_state["pipeline"] is not None,
        model_path=MODEL_PATH,
        uptime_seconds=round(time.time() - loaded_at, 2) if loaded_at else 0,
    )


@app.post("/predict", response_model=PredictResponse, tags=["classify"])
def predict(req: PredictRequest):
    """Classify a single message as spam or ham."""
    if model_state["pipeline"] is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    return predict_one(req.text)


@app.post("/predict/batch", response_model=BatchPredictResponse, tags=["classify"])
def predict_batch(req: BatchPredictRequest):
    """Classify multiple messages in one request."""
    if model_state["pipeline"] is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    results = [predict_one(text) for text in req.texts]
    spam_count = sum(1 for r in results if r.label == 1)

    return BatchPredictResponse(
        results=results,
        total=len(results),
        spam_count=spam_count,
        ham_count=len(results) - spam_count,
    )


# ── FastAPI testing (no uvicorn needed) ───────────────────────
if __name__ == "__main__":
    from fastapi.testclient import TestClient

    if not os.path.exists(MODEL_PATH):
        print(f"ERROR: {MODEL_PATH} not found. Run spam_classifier.py first.")
        exit(1)

    print("Testing API with TestClient...")
    with TestClient(app) as client:
        # Health check
        resp = client.get("/health")
        assert resp.status_code == 200
        health_data = resp.json()
        print(f"\nHealth: {health_data}")

        # Single prediction
        resp = client.post("/predict", json={"text": "WINNER! You've won a FREE prize!"})
        assert resp.status_code == 200
        result = resp.json()
        print(f"\nSpam prediction: {result}")
        assert result["prediction"] == "spam"

        resp = client.post("/predict", json={"text": "Hey, are you free for coffee tomorrow?"})
        assert resp.status_code == 200
        result = resp.json()
        print(f"Ham prediction:  {result}")
        assert result["prediction"] == "ham"

        # Batch prediction
        resp = client.post("/predict/batch", json={
            "texts": [
                "Click here to claim your FREE gift!",
                "The meeting is rescheduled to 2pm",
                "Earn £1000/day from home! No experience!",
                "Thanks for the birthday message!",
            ]
        })
        assert resp.status_code == 200
        batch = resp.json()
        print(f"\nBatch: {batch['total']} messages — {batch['spam_count']} spam, {batch['ham_count']} ham")
        for r in batch["results"]:
            icon = "🚫" if r["prediction"] == "spam" else "✓"
            conf = f" ({r['confidence']:.0%})" if r["confidence"] else ""
            print(f"  {icon} [{r['prediction']}]{conf} '{r['text'][:50]}'")

        # Validation errors
        resp = client.post("/predict", json={"text": ""})
        assert resp.status_code == 422, "Empty text should fail validation"

    print("\nAll API tests passed! ✓")
    print(f"\nTo run as a server:")
    print(f"  uvicorn api:app --reload")
    print(f"  Open http://localhost:8000/docs for interactive API docs")
