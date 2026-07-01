"""
Phase 8 — Lesson 1: Machine Learning Concepts

No library magic here — we build core ML concepts from scratch
using only NumPy so you understand WHAT the libraries are doing.

Key ideas:
  - What IS a model?
  - What IS training?
  - What IS loss / gradient descent?
  - Bias-variance tradeoff
  - Evaluation metrics

Install: uv add numpy scikit-learn
"""
import numpy as np

rng = np.random.default_rng(42)

# ── 1. What is a model? ───────────────────────────────────────
print("=" * 60)
print("1. WHAT IS A MODEL?")
print("=" * 60)

model_explanation = """
A model is a function:  f(X) → ŷ  (X = features, ŷ = prediction)

It has PARAMETERS (weights) that are learned from data.

Simplest example: linear regression
  ŷ = w₀ + w₁·x₁ + w₂·x₂ + ...

Before training:  w₀ = 0, w₁ = 0  (random initialization)
After training:   w₀ = 5.2, w₁ = 3.7  (learned from data)

In JS terms: a model is like a pure function with coefficients.
Training = finding the coefficients that minimize error.
"""
print(model_explanation)


# ── 2. Loss function — measuring "how wrong" ─────────────────
print("=" * 60)
print("2. LOSS FUNCTION")
print("=" * 60)

loss_explanation = """
Loss = how far off our predictions are from reality.

Common loss functions:
  Regression:     MSE = (1/n) Σ (y - ŷ)²     (mean squared error)
                  MAE = (1/n) Σ |y - ŷ|       (mean absolute error)

  Classification: Cross-entropy = -Σ y·log(ŷ)  (log loss)
                  Accuracy = (correct predictions) / total

Goal of training: minimize the loss.
"""
print(loss_explanation)

# Implement MSE from scratch
def mse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.mean((y_true - y_pred) ** 2))

def mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.mean(np.abs(y_true - y_pred)))

y_true = np.array([3.0, -0.5, 2.0, 7.0])
y_pred = np.array([2.5,  0.0, 2.0, 8.0])
print(f"y_true: {y_true}")
print(f"y_pred: {y_pred}")
print(f"MSE:    {mse(y_true, y_pred):.4f}")
print(f"MAE:    {mae(y_true, y_pred):.4f}")


# ── 3. Gradient descent — how training works ─────────────────
print("\n" + "=" * 60)
print("3. GRADIENT DESCENT — training from scratch")
print("=" * 60)

gd_explanation = """
Gradient descent: iteratively move the parameters in the direction
that DECREASES the loss.

  1. Compute prediction: ŷ = w·X
  2. Compute loss: L = MSE(y, ŷ)
  3. Compute gradient: dL/dw  (how much does loss change if we nudge w?)
  4. Update: w = w - learning_rate × gradient
  5. Repeat until loss stops improving

This is exactly what PyTorch's optimizer.step() does.
"""
print(gd_explanation)

# Implement linear regression with gradient descent
np.random.seed(42)
X_true = rng.uniform(0, 10, size=100)
y_true_lr = 3.5 * X_true + 7.0 + rng.normal(0, 2, size=100)   # y = 3.5x + 7 + noise

# Initialize parameters
w = 0.0    # weight (slope)
b = 0.0    # bias (intercept)
lr = 0.001   # learning rate

print("Training linear regression with gradient descent:")
for epoch in range(200):
    y_pred = w * X_true + b

    # Gradients (derived analytically for MSE)
    dw = -2 * np.mean(X_true * (y_true_lr - y_pred))
    db = -2 * np.mean(y_true_lr - y_pred)

    # Update
    w -= lr * dw
    b -= lr * db

    if epoch % 50 == 0:
        loss = mse(y_true_lr, y_pred)
        print(f"  Epoch {epoch:3d}: loss={loss:.4f}  w={w:.3f}  b={b:.3f}")

print(f"\nTrue:    w=3.5  b=7.0")
print(f"Learned: w={w:.3f}  b={b:.3f}  ✓")
assert abs(w - 3.5) < 0.5, "Weight should be close to 3.5"
assert abs(b - 7.0) < 2.0, "Bias should be close to 7.0"


# ── 4. Train/Val/Test split ───────────────────────────────────
print("\n" + "=" * 60)
print("4. DATA SPLITTING — train / validation / test")
print("=" * 60)

split_explanation = """
Why split data?
  You want to know how well your model generalizes to NEW data it
  has never seen. If you train and evaluate on the SAME data, the
  model can just memorize it (overfitting).

Three splits:
  Train (70-80%): model learns from this
  Validation (10-15%): you tune hyperparameters using this
  Test (10-15%): final evaluation — touch this ONLY ONCE at the end

Golden rule: NEVER use test data to make decisions.
  If you use test data to pick between models, it becomes
  de facto validation data, and you need a new held-out test set.

JS comparison: like having separate unit tests (val) and E2E tests (test)
"""
print(split_explanation)

from sklearn.model_selection import train_test_split

X = rng.random((1000, 10))
y = rng.integers(0, 2, size=1000)

# Standard split
X_train, X_temp, y_train, y_temp = train_test_split(X, y, test_size=0.3, random_state=42)
X_val, X_test, y_val, y_test = train_test_split(X_temp, y_temp, test_size=0.5, random_state=42)

print(f"Train: {X_train.shape}  ({len(X_train)/len(X)*100:.0f}%)")
print(f"Val:   {X_val.shape}   ({len(X_val)/len(X)*100:.0f}%)")
print(f"Test:  {X_test.shape}   ({len(X_test)/len(X)*100:.0f}%)")


# ── 5. Bias-Variance Tradeoff ─────────────────────────────────
print("\n" + "=" * 60)
print("5. BIAS-VARIANCE TRADEOFF")
print("=" * 60)

bv_explanation = """
Two types of error:

High Bias (underfitting):
  - Model is too simple to capture patterns in data
  - High training error AND high validation error
  - Solution: more features, more complex model, train longer

High Variance (overfitting):
  - Model memorizes training data, doesn't generalize
  - Low training error BUT high validation error
  - Solution: more data, regularization, simpler model, dropout

Sweet spot: low bias AND low variance
  - Watch the train/val loss curves
  - Stop training when val loss starts increasing (early stopping)

       |            Model Complexity →
  Loss |  underfitting   sweet spot   overfitting
       |  ↑↑ bias        ↓ both       ↑↑ variance
       |
       Train loss:  high ──────── low ──── very low
       Val loss:    high ──── low ──────── high again
"""
print(bv_explanation)

# Demonstrate overfitting with polynomial degrees
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline

# True function: y = sin(2πx) + noise
X_demo = rng.uniform(0, 1, 30)
y_demo = np.sin(2 * np.pi * X_demo) + rng.normal(0, 0.3, 30)
X_demo = X_demo.reshape(-1, 1)

X_test_demo = np.linspace(0, 1, 100).reshape(-1, 1)

print("Polynomial degree vs train/test error:")
for degree in [1, 3, 9, 15]:
    model = make_pipeline(PolynomialFeatures(degree), LinearRegression())
    model.fit(X_demo, y_demo)
    train_err = mse(y_demo, model.predict(X_demo))
    test_err  = mse(np.sin(2*np.pi*X_test_demo.ravel()), model.predict(X_test_demo))
    label = "← underfitting" if degree == 1 else ("← overfitting" if degree >= 9 else "← good fit")
    print(f"  degree={degree:2d}: train_mse={train_err:.4f}  test_mse={test_err:.4f}  {label}")


# ── 6. Evaluation Metrics ─────────────────────────────────────
print("\n" + "=" * 60)
print("6. EVALUATION METRICS")
print("=" * 60)

# Implement from scratch
def confusion_matrix_manual(y_true, y_pred):
    TP = np.sum((y_true == 1) & (y_pred == 1))
    TN = np.sum((y_true == 0) & (y_pred == 0))
    FP = np.sum((y_true == 0) & (y_pred == 1))  # false alarm
    FN = np.sum((y_true == 1) & (y_pred == 0))  # miss
    return TP, TN, FP, FN

def metrics(y_true, y_pred):
    TP, TN, FP, FN = confusion_matrix_manual(y_true, y_pred)
    accuracy  = (TP + TN) / len(y_true)
    precision = TP / (TP + FP) if (TP + FP) > 0 else 0
    recall    = TP / (TP + FN) if (TP + FN) > 0 else 0
    f1        = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
    return {"accuracy": accuracy, "precision": precision, "recall": recall, "f1": f1,
            "TP": TP, "TN": TN, "FP": FP, "FN": FN}

y_true = np.array([1, 0, 1, 1, 0, 1, 0, 0, 1, 0])
y_pred = np.array([1, 0, 1, 0, 0, 1, 1, 0, 1, 0])

m = metrics(y_true, y_pred)
print(f"Accuracy:  {m['accuracy']:.2f}  (correct / total)")
print(f"Precision: {m['precision']:.2f}  (of predicted positive, how many are actually positive)")
print(f"Recall:    {m['recall']:.2f}  (of actual positives, how many did we catch)")
print(f"F1:        {m['f1']:.2f}  (harmonic mean of precision and recall)")
print(f"\nConfusion matrix:")
print(f"  TP={m['TP']} FP={m['FP']}")
print(f"  FN={m['FN']} TN={m['TN']}")

tradeoff = """
Precision vs Recall tradeoff:
  High precision: very confident when you say "positive" — but miss some
  High recall:    catch all positives — but with more false alarms

When to prioritize:
  Spam filter:    high precision (don't delete real emails!)
  Cancer screen:  high recall    (don't miss any cancer!)
  F1 score:       balanced metric when both matter
"""
print(tradeoff)

print("Lesson 1 complete — run lesson 2 for scikit-learn basics!")
