"""
Phase 8 — Machine Learning Interview Questions & Answers
Run: python q_and_a.py

Q1. What is the difference between fit(), transform(), and fit_transform()?
Q2. Explain precision vs recall — when do you optimize for each?
Q3. What is regularization and why is it used?
Q4. What is cross-validation and why is it better than a single train/test split?
Q5. What is data leakage and how does a Pipeline prevent it?
Q6. What is feature importance and how do different models expose it?
Q7. What is the difference between hyperparameters and model parameters?
Q8. How would you handle a very imbalanced dataset (e.g., 99% negative)?
"""
import numpy as np
from sklearn.datasets import make_classification, load_breast_cancer
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                              f1_score, classification_report)

# ── Q1 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q1: fit() vs transform() vs fit_transform()")
print("=" * 60)

Q1 = """
fit(X):
  LEARNS statistics from the data (mean, std, vocabulary, etc.)
  Does NOT transform. Returns the fitted estimator.
  ⚠️  ONLY call on TRAINING data.

transform(X):
  APPLIES the learned statistics to data.
  Call on training data AND test data using the SAME fitted params.

fit_transform(X):
  fit() + transform() in one step. More efficient than calling both.
  ⚠️  Use ONLY on training data. Never on test data.
  (If you call fit_transform on test data, it learns NEW stats → leakage!)

.predict(X) / .fit(X, y):
  Model-specific methods. fit() learns weights; predict() uses them.

Decision tree:
  All estimators: call .fit() to learn, .transform() or .predict() to apply.
  fit_transform is a shortcut for the training set only.

Real-world rule:
  X_train_scaled = scaler.fit_transform(X_train)   # learn + apply
  X_test_scaled  = scaler.transform(X_test)         # apply learned stats
"""
print(Q1)

scaler = StandardScaler()
X_demo = np.array([[1.0, 100.0], [2.0, 200.0], [3.0, 150.0]])

# fit stores mean and std
scaler.fit(X_demo)
print(f"Learned mean:  {scaler.mean_}")
print(f"Learned std:   {scaler.scale_}")

X_scaled = scaler.transform(X_demo)
print(f"Transformed:\n{X_scaled.round(4)}")
print(f"Mean after:   {X_scaled.mean(axis=0).round(10)}  (should be ~0)")
print()


# ── Q2 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q2: Precision vs Recall — when to optimize for each")
print("=" * 60)

Q2 = """
Precision = TP / (TP + FP)
  "Of all predictions = POSITIVE, how many are actually positive?"
  Optimizing precision: fewer false positives

Recall = TP / (TP + FN)
  "Of all ACTUAL positives, how many did we catch?"
  Optimizing recall: fewer false negatives

Classic tradeoff:
  Raising the classification threshold → higher precision, lower recall
  Lowering the threshold → higher recall, lower precision

When to use each:

HIGH PRECISION scenarios (FP is very costly):
  Spam filter: a false positive = real email deleted → user is furious
  Legal document review: accusing an innocent person → serious harm
  Content moderation: wrongly removing a valid post → user backlash

HIGH RECALL scenarios (FN is very costly):
  Medical diagnosis: missing cancer = patient goes untreated → death risk
  Fraud detection: missing fraud = financial loss
  Security threat detection: missing a threat = breach
  Disease screening: miss no one who might have it

F1 score = 2 × (precision × recall) / (precision + recall)
  Harmonic mean — good BALANCED metric when both matter equally
  Always lower than the arithmetic mean of P and R

F-beta score: F_β = (1 + β²) × P × R / (β² × P + R)
  β < 1: weight precision more
  β > 1: weight recall more (β=2 is common for recall-focused tasks)
"""
print(Q2)

y_true = np.array([1,0,1,1,0,1,0,0,1,0, 1,1,0,0,1])
y_pred = np.array([1,0,1,0,0,1,1,0,1,0, 1,0,0,0,1])  # has FP and FN

p = precision_score(y_true, y_pred)
r = recall_score(y_true, y_pred)
f = f1_score(y_true, y_pred)
print(f"Precision: {p:.4f}")
print(f"Recall:    {r:.4f}")
print(f"F1:        {f:.4f}  (always ≤ min(P, R) × something)")
print()


# ── Q3 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q3: Regularization — preventing overfitting")
print("=" * 60)

Q3 = """
Problem: models can MEMORIZE training data (large weights fit noise).
  High weights → high variance → overfitting

Regularization: add a penalty for large weights to the loss function.
  Model pays a cost for having large weights → weights shrink → simpler model

L1 (Lasso):   Loss + α × Σ|w|     → many weights become exactly 0 (sparse)
L2 (Ridge):   Loss + α × Σw²      → all weights shrink, none exactly 0
Elastic Net:  Loss + α₁ × Σ|w| + α₂ × Σw²  → combines L1 and L2

Parameter: α (sklearn: alpha or C)
  C = 1/alpha (LogisticRegression uses C):
    High C (e.g., C=100): low regularization → model fits training harder
    Low C (e.g., C=0.01): high regularization → model is more conservative

Other forms of regularization:
  - Dropout (neural networks): randomly zero out neurons during training
  - Early stopping: stop training when validation loss starts increasing
  - Data augmentation: artificially create more training samples
  - Weight decay: same as L2 in neural networks
"""
print(Q3)

rng = np.random.default_rng(42)
X_reg = rng.random((50, 20))  # 50 samples, 20 features
y_reg = X_reg[:, 0] + rng.normal(0, 0.5, 50)  # only feature 0 matters

X_tr, X_te = X_reg[:40], X_reg[40:]
y_tr, y_te = y_reg[:40], y_reg[40:]

from sklearn.metrics import mean_squared_error
print("Regularization effect on weights:")
for alpha in [0.001, 0.1, 10.0]:
    ridge = Ridge(alpha=alpha).fit(X_tr, y_tr)
    lasso = Lasso(alpha=alpha, max_iter=10000).fit(X_tr, y_tr)
    r_nonzero = np.sum(np.abs(ridge.coef_) > 0.01)
    l_nonzero = np.sum(lasso.coef_ != 0)
    print(f"  alpha={alpha:6}: Ridge {r_nonzero}/20 active  |  Lasso {l_nonzero}/20 active")
print()


# ── Q4 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q4: Cross-validation vs single train/test split")
print("=" * 60)

Q4 = """
Single train/test split problems:
  - Results depend on which random 20% ended up in the test set
  - High variance: different random_state → very different accuracy
  - No signal if the single split was "easy" or "hard"

K-fold cross-validation:
  - Split data into K equal folds
  - Train on K-1 folds, test on the remaining fold
  - Rotate: each fold serves as the test set exactly once
  - Final score = mean ± std of K scores
  - Lower std = more consistent, generalizable model

Benefits:
  + Every sample is used for both training and testing
  + K estimates of generalization performance (not just 1)
  + The std gives you an honest uncertainty estimate
  + Detects overfitting: if train >> val, there's a problem

Stratified K-fold (for classification):
  Ensures each fold has the same class distribution as the full dataset.
  Critical for imbalanced datasets.

Leave-One-Out CV (LOOCV):
  K = n (one sample as test, train on all others)
  Very high variance, expensive. Use only for tiny datasets.

Typical K: 5 (for speed) or 10 (for more stable estimates)
"""
print(Q4)

data = load_breast_cancer()
pipe = Pipeline([("scaler", StandardScaler()), ("model", LogisticRegression(max_iter=1000, random_state=42))])

# Compare single split vs 10-fold CV
X_tr, X_te, y_tr, y_te = train_test_split(data.data, data.target, test_size=0.2, random_state=42)
pipe.fit(X_tr, y_tr)
single_acc = accuracy_score(y_te, pipe.predict(X_te))

cv_scores = cross_val_score(pipe, data.data, data.target, cv=10, scoring="accuracy")

print(f"Single split accuracy: {single_acc:.4f}  (one number, could be lucky or unlucky)")
print(f"10-fold CV accuracy:   {cv_scores.mean():.4f} ± {cv_scores.std():.4f}  (trustworthy)")
print(f"CV scores: {cv_scores.round(4)}")
print()


# ── Q5 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q5: Data Leakage and how Pipeline prevents it")
print("=" * 60)

Q5 = """
Data leakage: information from the TEST SET contaminates training.
The model appears to perform well but fails in production.

Common leakage sources:

1. Scaling before splitting:
   ❌ scaler.fit(X_all)  # test data affects scaling
      X_train, X_test = split(X_scaled)
   ✅ scaler.fit(X_train) → scaler.transform(X_test)

2. Feature engineering on all data:
   ❌ df["feat"] = df.groupby("id")["val"].transform("mean")  # then split
   ✅ Compute groupby ONLY on train, then apply to test

3. Target leakage: a feature that wouldn't be available at prediction time
   Example: "was_treated" as a feature when predicting treatment outcome

4. Temporal leakage: using future data to predict the past
   Always split time-series data chronologically, not randomly!

Pipeline prevents leakage:
  pipe = Pipeline([("scaler", StandardScaler()), ("model", LR())])
  pipe.fit(X_train, y_train)   # scaler.fit only sees X_train
  pipe.predict(X_test)         # scaler.transform uses train's mean/std

  In cross_val_score(pipe, X, y): the scaler is re-fit on EACH fold's
  training portion → no fold's test data leaks into the scaling.
"""
print(Q5)
print()


# ── Q6 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q6: Feature Importance — how each model exposes it")
print("=" * 60)

Q6 = """
Understanding WHICH features drive predictions is critical for:
  - Debugging (model relying on spurious correlations?)
  - Feature selection (remove low-importance features)
  - Business insight (which factor matters most?)

Different models, different methods:

1. Tree-based (Decision Tree, Random Forest, XGBoost):
   model.feature_importances_
   = mean decrease in impurity (Gini) across all splits
   ✅ Built-in, fast
   ❌ Can overrate high-cardinality features (many unique values)

2. Logistic/Linear Regression:
   model.coef_
   = weight per feature (need scaled features for comparison!)
   ✅ Directly interpretable
   ❌ Unreliable with correlated features

3. Permutation Importance (model-agnostic):
   from sklearn.inspection import permutation_importance
   Shuffle one feature at a time → measure accuracy drop
   = "how much does the model rely on this feature?"
   ✅ Works for ANY model, measures actual importance
   ❌ Slow (one pass per feature)

4. SHAP (SHapley Additive exPlanations):
   pip install shap
   = game theory approach — explains EACH PREDICTION individually
   ✅ Most reliable, handles feature interactions
   ❌ Slower, more complex
"""
print(Q6)

rf = RandomForestClassifier(n_estimators=100, random_state=42)
rf.fit(data.data, data.target)
top5 = np.argsort(rf.feature_importances_)[-5:][::-1]
print("Random Forest top 5 features (breast cancer):")
for i in top5:
    print(f"  {data.feature_names[i]:30s}: {rf.feature_importances_[i]:.4f}")
print()


# ── Q7 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q7: Hyperparameters vs Model Parameters")
print("=" * 60)

Q7 = """
Model parameters: LEARNED during training from data
  - Neural network weights (w₁, w₂, ...)
  - Logistic regression coefficients
  - Decision tree split thresholds
  → YOU don't set these — gradient descent / OLS finds them

Hyperparameters: set BEFORE training by the developer
  - Learning rate, batch size, n_estimators
  - max_depth, C, kernel, alpha
  - Number of layers/neurons
  → YOU choose these — and they control HOW training happens

Tuning hyperparameters:
  GridSearchCV: exhaustive search over a grid
  RandomizedSearchCV: random samples from distributions (faster)
  Bayesian optimization: smarter search (optuna, hyperopt libraries)
  Manual: intuition + learning curves

The trick: hyperparameters must be tuned using VALIDATION data,
not test data. Use cross-validation:
  model_params = learned during fit()
  hyperparams  = tuned during GridSearchCV using CV
  test set     = untouched until final evaluation
"""
print(Q7)
print()


# ── Q8 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q8: Handling Imbalanced Datasets")
print("=" * 60)

Q8 = """
Problem: if 99% of samples are class 0, a model that always predicts
class 0 achieves 99% accuracy — but is completely useless.

Techniques:

1. Use the right metric
   ❌ Accuracy is misleading on imbalanced data
   ✅ F1, precision, recall, ROC-AUC, PR-AUC (precision-recall curve)

2. Class weights in the model
   model = LogisticRegression(class_weight="balanced")
   model = RandomForestClassifier(class_weight="balanced")
   → sklearn computes n_samples / (n_classes × n_samples_per_class)

3. Resampling the training data
   Oversample minority: SMOTE (Synthetic Minority Over-sampling Technique)
     from imblearn.over_sampling import SMOTE
     X_res, y_res = SMOTE().fit_resample(X_train, y_train)
   Undersample majority: RandomUnderSampler

4. Adjust the decision threshold
   Default: predict class 1 if P(class=1) > 0.5
   For recall-focused: lower to 0.3 → catch more positives
   For precision-focused: raise to 0.7 → fewer false alarms

5. Ensemble methods (handles imbalance better naturally):
   Random Forest, XGBoost with scale_pos_weight

Rule: ALWAYS check class distribution before modeling.
  print(y.value_counts())  or  print(np.bincount(y))
"""
print(Q8)

X_imb, y_imb = make_classification(
    n_samples=1000, weights=[0.95, 0.05], random_state=42, n_features=10
)
print(f"Imbalanced dataset: {np.bincount(y_imb)}  (5% minority class)")

X_tr, X_te, y_tr, y_te = train_test_split(X_imb, y_imb, test_size=0.2, random_state=42, stratify=y_imb)

# Default model
lr_default = LogisticRegression(max_iter=1000, random_state=42).fit(X_tr, y_tr)
pred_default = lr_default.predict(X_te)

# Balanced model
lr_balanced = LogisticRegression(max_iter=1000, random_state=42, class_weight="balanced").fit(X_tr, y_tr)
pred_balanced = lr_balanced.predict(X_te)

print(f"\n{'Metric':<12} {'Default':>10} {'Balanced':>10}")
print("-" * 34)
for metric_name, fn in [("Accuracy", accuracy_score), ("Precision", precision_score), ("Recall", recall_score), ("F1", f1_score)]:
    d = fn(y_te, pred_default)
    b = fn(y_te, pred_balanced)
    print(f"  {metric_name:<10} {d:>10.4f} {b:>10.4f}")

print("\nNote: balanced weights dramatically improve recall (catching the rare class)")

print("\n" + "─" * 60)
print("All 8 Q&As complete! Key takeaways:")
print("  1. fit=learn stats, transform=apply, fit_transform=both (train only)")
print("  2. Precision=FP cost, Recall=FN cost, F1=balanced")
print("  3. Regularization penalizes large weights to prevent overfitting")
print("  4. Cross-val > single split: multiple honest estimates + std")
print("  5. Pipeline prevents leakage: scaler.fit only sees training data")
print("  6. feature_importances_ (trees), coef_ (linear), SHAP (universal)")
print("  7. Hyperparams=you choose before; params=model learns during training")
print("  8. Imbalanced data: use class_weight='balanced' + F1/recall metrics")
