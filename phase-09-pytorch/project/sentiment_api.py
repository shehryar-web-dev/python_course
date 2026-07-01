"""
Phase 9 Project — Sentiment Analysis API with FastAPI + Hugging Face

Exposes two models via REST:
  1. Lightweight: logistic regression on TF-IDF features (fast, no GPU)
  2. Transformer: distilbert-base-uncased (accurate, larger)

Endpoints:
  POST /predict/fast        — TF-IDF + LR (< 10ms)
  POST /predict/transformer — DistilBERT (50-500ms depending on hardware)
  POST /predict/batch       — LR batch for multiple texts
  GET  /health              — model status + device info

Steps to run:
  1. Train the lightweight model: python train_lightweight.py
  2. Start API: uvicorn sentiment_api:app --reload
  3. Test at: http://localhost:8000/docs

Or run directly: python sentiment_api.py (uses TestClient)
"""
import os
import time
import joblib
import numpy as np
from contextlib import asynccontextmanager
from typing import Optional

import torch
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

MODEL_PATH = "sentiment_lr_model.pkl"

# Global state loaded at startup
state: dict = {
    "lr_pipeline": None,
    "hf_pipeline": None,
    "device": "cpu",
    "started_at": None,
}


# ── Lifespan ──────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    state["started_at"] = time.time()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    state["device"] = device

    # Load lightweight model
    if os.path.exists(MODEL_PATH):
        state["lr_pipeline"] = joblib.load(MODEL_PATH)
        print(f"Lightweight model loaded from {MODEL_PATH}")
    else:
        print(f"WARNING: {MODEL_PATH} not found. Run train_lightweight.py first.")

    # Optionally load Hugging Face model
    try:
        from transformers import pipeline as hf_pipeline
        hf_device = 0 if torch.cuda.is_available() else -1
        state["hf_pipeline"] = hf_pipeline(
            "sentiment-analysis",
            model="distilbert-base-uncased-finetuned-sst-2-english",
            device=hf_device,
        )
        print(f"HuggingFace DistilBERT loaded on {device}")
    except ImportError:
        print("transformers not installed — /predict/transformer disabled")

    yield

    state["lr_pipeline"] = None
    state["hf_pipeline"] = None


app = FastAPI(
    title="Sentiment Analysis API",
    description="Fast (TF-IDF+LR) and accurate (DistilBERT) sentiment classification",
    version="1.0.0",
    lifespan=lifespan,
)


# ── Schemas ───────────────────────────────────────────────────
class TextRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)


class BatchRequest(BaseModel):
    texts: list[str] = Field(..., min_length=1, max_length=50)


class SentimentResult(BaseModel):
    text: str
    label: str          # "POSITIVE" or "NEGATIVE"
    score: float        # confidence [0, 1]
    model: str          # which model was used


class BatchResult(BaseModel):
    results: list[SentimentResult]
    total: int
    positive_count: int
    negative_count: int
    model: str
    latency_ms: float


class HealthResponse(BaseModel):
    status: str
    lightweight_model: bool
    transformer_model: bool
    device: str
    uptime_seconds: float


# ── Endpoints ─────────────────────────────────────────────────
@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(
        status="ok",
        lightweight_model=state["lr_pipeline"] is not None,
        transformer_model=state["hf_pipeline"] is not None,
        device=state["device"],
        uptime_seconds=round(time.time() - state["started_at"], 2),
    )


@app.post("/predict/fast", response_model=SentimentResult, tags=["predict"])
def predict_fast(req: TextRequest):
    """Classify sentiment using TF-IDF + Logistic Regression (< 10ms)."""
    if state["lr_pipeline"] is None:
        raise HTTPException(503, detail="Lightweight model not loaded. Run train_lightweight.py first.")

    pipe = state["lr_pipeline"]
    label_int = int(pipe.predict([req.text])[0])
    proba = pipe.predict_proba([req.text])[0]
    score = float(proba[label_int])
    label = "POSITIVE" if label_int == 1 else "NEGATIVE"

    return SentimentResult(text=req.text, label=label, score=round(score, 4), model="tfidf-lr")


@app.post("/predict/transformer", response_model=SentimentResult, tags=["predict"])
def predict_transformer(req: TextRequest):
    """Classify sentiment using DistilBERT (50-500ms, more accurate)."""
    if state["hf_pipeline"] is None:
        raise HTTPException(
            503,
            detail="Transformer model not loaded. Install transformers: uv add transformers"
        )

    result = state["hf_pipeline"](req.text)[0]
    return SentimentResult(
        text=req.text,
        label=result["label"],
        score=round(result["score"], 4),
        model="distilbert-base-uncased-finetuned-sst-2-english",
    )


@app.post("/predict/batch", response_model=BatchResult, tags=["predict"])
def predict_batch(req: BatchRequest):
    """Batch sentiment classification using TF-IDF + LR."""
    if state["lr_pipeline"] is None:
        raise HTTPException(503, detail="Lightweight model not loaded.")

    t0 = time.perf_counter()
    pipe = state["lr_pipeline"]
    labels_int = pipe.predict(req.texts)
    probas     = pipe.predict_proba(req.texts)

    results = []
    for text, label_int, proba in zip(req.texts, labels_int, probas):
        label = "POSITIVE" if label_int == 1 else "NEGATIVE"
        results.append(SentimentResult(
            text=text, label=label, score=round(float(proba[label_int]), 4), model="tfidf-lr"
        ))

    latency = (time.perf_counter() - t0) * 1000
    pos = sum(1 for r in results if r.label == "POSITIVE")

    return BatchResult(
        results=results,
        total=len(results),
        positive_count=pos,
        negative_count=len(results) - pos,
        model="tfidf-lr",
        latency_ms=round(latency, 2),
    )


# ── Run with TestClient when executed directly ────────────────
if __name__ == "__main__":
    from fastapi.testclient import TestClient

    print("Testing Sentiment API with TestClient...")
    with TestClient(app) as client:
        # Health check
        resp = client.get("/health")
        assert resp.status_code == 200
        h = resp.json()
        print(f"\nHealth: {h}")

        if h["lightweight_model"]:
            # Fast prediction
            resp = client.post("/predict/fast", json={"text": "I absolutely love this!"})
            assert resp.status_code == 200
            r = resp.json()
            print(f"\nFast prediction: {r}")
            assert r["label"] in ("POSITIVE", "NEGATIVE")
            assert 0.0 <= r["score"] <= 1.0

            # Batch prediction
            resp = client.post("/predict/batch", json={
                "texts": [
                    "Amazing product, highly recommend!",
                    "Waste of money, very disappointed.",
                    "It's fine, nothing special.",
                ]
            })
            assert resp.status_code == 200
            batch = resp.json()
            print(f"\nBatch: {batch['total']} texts, {batch['positive_count']} positive, {batch['latency_ms']}ms")
            for r in batch["results"]:
                icon = "+" if r["label"] == "POSITIVE" else "-"
                print(f"  [{icon}] ({r['score']:.2f}) '{r['text'][:50]}'")
        else:
            print("\nLightweight model not loaded — run train_lightweight.py first")

        if h["transformer_model"]:
            resp = client.post("/predict/transformer", json={"text": "This is extraordinary!"})
            assert resp.status_code == 200
            r = resp.json()
            print(f"\nTransformer prediction: {r}")

    print("\nAPI tests complete!")
    print("\nTo start as a server:")
    print("  uvicorn sentiment_api:app --reload")
    print("  → http://localhost:8000/docs")
