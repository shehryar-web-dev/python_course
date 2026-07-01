"""
Exercise 02 — Compare 3 Classifiers and Explain Tradeoffs

Goal:
  Train Logistic Regression, Random Forest, and SVM on the same dataset.
  Compare them across accuracy, F1, training speed, and inference speed.
  Write a recommendation with justification.

Dataset: digits (8x8 images of handwritten digits 0-9)

Run: python exercise_02.py
All assertions must pass.
"""
import time
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, f1_score

# Load dataset
digits = load_digits()
X, y = digits.data, digits.target  # 8x8=64 features, 10 classes

print("=" * 60)
print("DATASET: DIGITS (handwritten 0-9 recognition)")
print("=" * 60)
print(f"Shape: {X.shape}  ({X.shape[0]} images × {X.shape[1]} pixels)")
print(f"Classes: {np.unique(y).tolist()} (10 digits)")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)


# ── Helper function ───────────────────────────────────────────
def evaluate_classifier(name: str, pipeline: Pipeline) -> dict:
    """Train, evaluate, and time a classifier pipeline."""
    # Training time
    t0 = time.perf_counter()
    pipeline.fit(X_train, y_train)
    train_time = (time.perf_counter() - t0) * 1000

    # Inference time (on test set)
    t0 = time.perf_counter()
    y_pred = pipeline.predict(X_test)
    infer_time = (time.perf_counter() - t0) * 1000

    # 5-fold cross-validation (on train set only)
    cv_scores = cross_val_score(pipeline, X_train, y_train, cv=5, scoring="accuracy")

    acc = accuracy_score(y_test, y_pred)
    f1  = f1_score(y_test, y_pred, average="macro")

    return {
        "name": name,
        "accuracy": acc,
        "f1": f1,
        "cv_mean": cv_scores.mean(),
        "cv_std": cv_scores.std(),
        "train_ms": train_time,
        "infer_ms": infer_time,
        "y_pred": y_pred,
    }


# ── 3 Classifiers ─────────────────────────────────────────────
classifiers = [
    ("Logistic Regression", Pipeline([
        ("scaler", StandardScaler()),
        ("model",  LogisticRegression(C=1.0, max_iter=2000, random_state=42)),
    ])),
    ("Random Forest", Pipeline([
        ("model", RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)),
    ])),
    ("SVM (RBF)", Pipeline([
        ("scaler", StandardScaler()),
        ("model",  SVC(kernel="rbf", C=10.0, gamma="scale", random_state=42)),
    ])),
]

results = []
for name, pipe in classifiers:
    print(f"\nTraining {name}...", end=" ", flush=True)
    result = evaluate_classifier(name, pipe)
    results.append(result)
    print(f"done ({result['train_ms']:.0f}ms)")


# ── Comparison Table ──────────────────────────────────────────
print("\n" + "=" * 60)
print("COMPARISON TABLE")
print("=" * 60)

header = f"{'Model':<22} {'Acc':>7} {'F1':>7} {'CV±':>12} {'Train':>8} {'Infer':>8}"
print(header)
print("-" * 68)
for r in results:
    cv = f"{r['cv_mean']:.4f}±{r['cv_std']:.4f}"
    print(f"  {r['name']:<20} {r['accuracy']:>7.4f} {r['f1']:>7.4f} "
          f"{cv:>12} {r['train_ms']:>6.0f}ms {r['infer_ms']:>5.0f}ms")


# ── Analysis ──────────────────────────────────────────────────
print("\n" + "=" * 60)
print("ANALYSIS & RECOMMENDATION")
print("=" * 60)

best_accuracy = max(results, key=lambda r: r["accuracy"])
best_speed    = min(results, key=lambda r: r["train_ms"])
best_f1       = max(results, key=lambda r: r["f1"])

print(f"\nBest accuracy: {best_accuracy['name']} ({best_accuracy['accuracy']:.4f})")
print(f"Best F1:       {best_f1['name']} ({best_f1['f1']:.4f})")
print(f"Fastest train: {best_speed['name']} ({best_speed['train_ms']:.0f}ms)")

analysis = """
Tradeoff Analysis (digits dataset, 64 features, 10 classes):

Logistic Regression:
  + Very fast to train and predict
  + Interpretable weights (each pixel's contribution)
  + Good baseline for high-dimensional linear problems
  - Lower accuracy when classes aren't linearly separable

Random Forest:
  + No feature scaling needed
  + Robust to outliers
  + Handles non-linear patterns well
  + Feature importance built-in
  - Slower inference (passes through 100 trees)
  - Moderate accuracy on image-like features

SVM (RBF kernel):
  + Excellent for high-dimensional data
  + Generally highest accuracy on digit recognition
  + Robust to overfitting with proper C/gamma
  - Slower to train (O(n²) to O(n³))
  - Hard to interpret
  - Needs careful hyperparameter tuning

Recommendation for DIGIT RECOGNITION:
  SVM or Random Forest — both handle the 64-dimensional space well.
  If interpretability matters: Logistic Regression as a fast baseline.
  For production with real-time constraints: Logistic Regression.
  For best accuracy: SVM with tuned C and gamma.
"""
print(analysis)


# ── Assertions ────────────────────────────────────────────────
# All three must achieve reasonable accuracy on this easy dataset
for r in results:
    assert r["accuracy"] >= 0.93, f"{r['name']}: expected ≥ 0.93 accuracy, got {r['accuracy']:.4f}"
    assert r["f1"] >= 0.93, f"{r['name']}: expected ≥ 0.93 F1, got {r['f1']:.4f}"
    assert r["cv_mean"] >= 0.93, f"{r['name']}: expected ≥ 0.93 CV mean, got {r['cv_mean']:.4f}"
    assert r["train_ms"] < 60000, f"{r['name']}: training took too long ({r['train_ms']:.0f}ms)"

# Results are collected
assert len(results) == 3, "Should have results for all 3 classifiers"
assert best_accuracy["accuracy"] >= 0.95, "Best model should exceed 95% accuracy"

print("\nAll assertions passed! ✓")
print(f"All 3 classifiers achieved ≥93% accuracy on digits dataset")
