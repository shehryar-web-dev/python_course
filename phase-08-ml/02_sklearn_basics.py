"""
Phase 8 — Lesson 2: scikit-learn Basics

scikit-learn provides a UNIFIED API for every ML algorithm:
  .fit(X, y)         — train
  .predict(X)        — infer
  .score(X, y)       — evaluate
  .transform(X)      — preprocess (transforms only, no labels needed)
  .fit_transform(X)  — fit + transform in one step

This uniformity is sklearn's killer feature.

JS analogy: it's like every npm ML package having the exact same API.

Run: python 02_sklearn_basics.py
"""
import numpy as np
from sklearn.datasets import load_iris, make_classification, make_regression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

rng = np.random.default_rng(42)

# ── 1. The sklearn API contract ───────────────────────────────
print("=" * 60)
print("1. THE SKLEARN API CONTRACT")
print("=" * 60)

api_contract = """
EVERY sklearn estimator follows the same interface:

  estimator.fit(X_train, y_train)      # learn from data
  estimator.predict(X_test)            # make predictions
  estimator.score(X_test, y_test)      # evaluate (accuracy by default)

  transformer.fit(X_train)             # learn stats (mean, std...)
  transformer.transform(X_test)        # apply learned stats
  transformer.fit_transform(X_train)   # fit + transform together

Important: ALWAYS fit on training data only!
  ✅ scaler.fit(X_train); scaler.transform(X_test)
  ❌ scaler.fit(X_all); scaler.transform(X_test)
     → data leakage! Test statistics contaminate the scaler

JS comparison: like Express middleware that 'learns' from training requests
then applies the same transformation to production requests.
"""
print(api_contract)


# ── 2. Load real datasets ─────────────────────────────────────
print("=" * 60)
print("2. SKLEARN DATASETS — IRIS FLOWER CLASSIFIER")
print("=" * 60)

iris = load_iris()
X, y = iris.data, iris.target

print(f"Dataset: {iris.target_names.tolist()}")
print(f"X shape: {X.shape}  (150 samples × 4 features)")
print(f"y shape: {y.shape}  (0=setosa, 1=versicolor, 2=virginica)")
print(f"Feature names: {iris.feature_names}")
print(f"\nFirst 3 rows:\n{X[:3]}")
print(f"First 3 labels: {y[:3]}")


# ── 3. train_test_split ───────────────────────────────────────
print("\n" + "=" * 60)
print("3. TRAIN/TEST SPLIT")
print("=" * 60)

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,    # 20% test
    random_state=42,  # reproducible
    stratify=y,       # keep class proportions (crucial for imbalanced datasets!)
)

print(f"Train: {X_train.shape[0]} samples")
print(f"Test:  {X_test.shape[0]} samples")

# Verify stratification
for cls in [0, 1, 2]:
    train_pct = np.sum(y_train == cls) / len(y_train) * 100
    test_pct  = np.sum(y_test  == cls) / len(y_test)  * 100
    print(f"  Class {cls}: train={train_pct:.0f}%  test={test_pct:.0f}%  (should be equal)")


# ── 4. Feature Scaling / Preprocessing ───────────────────────
print("\n" + "=" * 60)
print("4. FEATURE SCALING")
print("=" * 60)

scaling_explanation = """
Why scale features?
  Many algorithms (LR, SVM, KNN, neural nets) use distance or
  gradient descent. If one feature is [0-1] and another is [0-100000],
  the large-scale feature dominates everything.

StandardScaler: z-score normalization — mean=0, std=1
  Xscaled = (X - mean) / std
  Use for: most algorithms (default choice)

MinMaxScaler: scales to [0, 1] range
  Xscaled = (X - min) / (max - min)
  Use for: when you need bounded values (e.g., image pixels → [0,1])

CRITICAL: fit ONLY on training data, then transform both:
"""
print(scaling_explanation)

# StandardScaler
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)   # fit on train
X_test_scaled  = scaler.transform(X_test)         # apply to test (same stats!)

print("Before scaling:")
print(f"  Train feature means: {X_train.mean(axis=0).round(2)}")
print(f"  Train feature stds:  {X_train.std(axis=0).round(2)}")

print("\nAfter StandardScaler:")
print(f"  Train feature means: {X_train_scaled.mean(axis=0).round(5)}")
print(f"  Train feature stds:  {X_train_scaled.std(axis=0).round(5)}")

# Verify: test uses TRAIN stats (not test stats!)
assert abs(X_train_scaled.mean()) < 0.01, "Train should be ~0 mean"
print("\nScaler correctly fit on train data only ✓")


# ── 5. Label Encoding and One-Hot Encoding ────────────────────
print("\n" + "=" * 60)
print("5. ENCODING CATEGORICAL FEATURES")
print("=" * 60)

encoding_explanation = """
ML models need NUMBERS. Categorical variables need encoding.

LabelEncoder: category → integer (0, 1, 2, ...)
  ⚠️  Implies ordinal ordering (cat=0 < dog=1 < fish=2)
  Use for: target labels (y) or truly ordinal features

OneHotEncoder: category → binary columns
  cat=[1,0,0], dog=[0,1,0], fish=[0,0,1]
  ✅ No false ordering
  Use for: nominal features in X (the inputs)

pandas get_dummies() is an easy alternative to OneHotEncoder.
"""
print(encoding_explanation)

# LabelEncoder for target labels
animals = np.array(["cat", "dog", "fish", "dog", "cat"])
le = LabelEncoder()
encoded = le.fit_transform(animals)
decoded = le.inverse_transform(encoded)

print(f"Original: {animals}")
print(f"Encoded:  {encoded}")
print(f"Decoded:  {decoded}")
print(f"Classes:  {le.classes_}")

# OneHotEncoder for features
ohe = OneHotEncoder(sparse_output=False)
categories = np.array(["red", "blue", "green", "blue", "red"]).reshape(-1, 1)
encoded_ohe = ohe.fit_transform(categories)
print(f"\nOneHotEncoded colors (blue, green, red):\n{encoded_ohe}")


# ── 6. First real model: Logistic Regression ──────────────────
print("\n" + "=" * 60)
print("6. LOGISTIC REGRESSION — IRIS CLASSIFIER")
print("=" * 60)

lr_explanation = """
LogisticRegression:
  - Name is misleading — it's a CLASSIFIER, not regression
  - For 2 classes: outputs probability with sigmoid function
  - For N classes: uses softmax (multinomial LR)
  - C parameter: regularization strength (C=high → less regularization)
  - max_iter: gradient descent iterations until convergence
  - Very interpretable: weights show feature importance
"""
print(lr_explanation)

model = LogisticRegression(C=1.0, max_iter=200, random_state=42)
model.fit(X_train_scaled, y_train)

y_pred = model.predict(X_test_scaled)
y_prob = model.predict_proba(X_test_scaled)   # probability per class

accuracy = accuracy_score(y_test, y_pred)
print(f"Accuracy: {accuracy:.4f}  ({accuracy*100:.1f}%)")

print(f"\nFirst 5 predictions:")
for i in range(5):
    probs = y_prob[i]
    predicted = iris.target_names[y_pred[i]]
    actual    = iris.target_names[y_test[i]]
    correct   = "✓" if y_pred[i] == y_test[i] else "✗"
    print(f"  {correct} Predicted={predicted:12s} Actual={actual:12s} "
          f"[P(setosa)={probs[0]:.2f} P(vers)={probs[1]:.2f} P(virg)={probs[2]:.2f}]")

print(f"\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=iris.target_names))


# ── 7. Classification report explained ───────────────────────
print("=" * 60)
print("7. READING A CLASSIFICATION REPORT")
print("=" * 60)

report_explanation = """
Classification report columns:
  precision: of all predicted as class X, what % actually are X?
  recall:    of all actual class X, what % did we correctly predict?
  f1-score:  harmonic mean of precision and recall (balanced metric)
  support:   number of actual samples in that class

macro avg:   average across classes, equal weight per class
weighted avg: average across classes, weighted by class size

Confusion matrix interpretation:
  Row = actual class
  Col = predicted class
  Diagonal = correct predictions
  Off-diagonal = mistakes (e.g., row 1, col 2 = predicted class 2, actually class 1)
"""
print(report_explanation)

cm = confusion_matrix(y_test, y_pred)
print("Confusion Matrix:")
print(f"  Classes: {iris.target_names.tolist()}")
print(cm)
print(f"\n  Diagonal (correct): {np.diag(cm).sum()} / {cm.sum()} = {np.diag(cm).sum()/cm.sum():.2%}")


# ── 8. feature_importances_ ───────────────────────────────────
print("\n" + "=" * 60)
print("8. FEATURE IMPORTANCE — WHAT DOES THE MODEL FOCUS ON?")
print("=" * 60)

importance_explanation = """
LogisticRegression gives us .coef_ (weights per class per feature).
Higher absolute value = more influence on prediction.
These are the SCALED weights, so features are comparable.
"""
print(importance_explanation)

print(f"Feature weights per class:")
for i, cls in enumerate(iris.target_names):
    weights = model.coef_[i]
    print(f"  {cls:12s}: ", end="")
    for j, feature in enumerate(iris.feature_names):
        short = feature.split(" ")[0]   # just first word
        print(f"{short}={weights[j]:+.2f}", end="  ")
    print()

print("\nLesson 2 complete — run lesson 3 for classification algorithms!")
