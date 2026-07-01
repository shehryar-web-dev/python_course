"""
Exercise 03 — GridSearchCV Hyperparameter Tuning

Goal:
  1. Train a Random Forest with default hyperparameters (baseline)
  2. Run GridSearchCV to find better hyperparameters
  3. Report the improvement in F1 score
  4. Use cross_val_score on the best estimator for final evaluation

Dataset: Wine (13 chemical properties → wine variety)

Run: python exercise_03.py
All assertions must pass.
"""
import numpy as np
from sklearn.datasets import load_wine
from sklearn.model_selection import (train_test_split, GridSearchCV,
                                      cross_val_score, StratifiedKFold)
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.metrics import f1_score, accuracy_score, classification_report

wine = load_wine()
X, y = wine.data, wine.target
class_names = wine.target_names.tolist()

print("=" * 60)
print("DATASET: WINE (chemical properties → variety)")
print("=" * 60)
print(f"Shape: {X.shape}  ({X.shape[0]} samples × {X.shape[1]} features)")
print(f"Classes: {class_names}")
print(f"Distribution: {dict(zip(class_names, np.bincount(y)))}")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)


# ── Step 1: Baseline (default hyperparameters) ────────────────
print("\n" + "=" * 60)
print("STEP 1: BASELINE (default hyperparameters)")
print("=" * 60)

baseline = Pipeline([
    ("imputer", SimpleImputer(strategy="mean")),
    ("model",   RandomForestClassifier(random_state=42, n_jobs=-1)),
])

baseline.fit(X_train, y_train)
baseline_pred = baseline.predict(X_test)

baseline_acc = accuracy_score(y_test, baseline_pred)
baseline_f1  = f1_score(y_test, baseline_pred, average="macro")

print(f"Accuracy: {baseline_acc:.4f}")
print(f"F1 macro: {baseline_f1:.4f}")
print(f"\nDefault hyperparameters:")
print(f"  n_estimators=100, max_depth=None, max_features='sqrt'")


# ── Step 2: GridSearchCV ──────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 2: GRIDSEARCHCV")
print("=" * 60)

param_grid = {
    "model__n_estimators":     [50, 100, 200],
    "model__max_depth":        [None, 5, 10, 20],
    "model__max_features":     ["sqrt", "log2"],
    "model__min_samples_split":[2, 5, 10],
}

total_combinations = 3 * 4 * 2 * 3
print(f"Grid: {total_combinations} combinations × 5-fold CV = {total_combinations*5} fits")

tuned_pipe = Pipeline([
    ("imputer", SimpleImputer(strategy="mean")),
    ("model",   RandomForestClassifier(random_state=42, n_jobs=-1)),
])

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

grid_search = GridSearchCV(
    tuned_pipe,
    param_grid,
    cv=cv,
    scoring="f1_macro",   # optimize for macro F1
    n_jobs=-1,
    verbose=0,
    refit=True,
)

grid_search.fit(X_train, y_train)

print(f"\nBest params:")
for k, v in grid_search.best_params_.items():
    short_key = k.replace("model__", "")
    print(f"  {short_key}: {v}")

print(f"\nBest CV F1: {grid_search.best_score_:.4f}")


# ── Step 3: Evaluate best model ───────────────────────────────
print("\n" + "=" * 60)
print("STEP 3: EVALUATE BEST MODEL ON TEST SET")
print("=" * 60)

best_pred = grid_search.predict(X_test)
tuned_acc = accuracy_score(y_test, best_pred)
tuned_f1  = f1_score(y_test, best_pred, average="macro")

print(f"Tuned accuracy: {tuned_acc:.4f}")
print(f"Tuned F1 macro: {tuned_f1:.4f}")

improvement_f1  = (tuned_f1  - baseline_f1)  / baseline_f1  * 100
improvement_acc = (tuned_acc - baseline_acc) / baseline_acc * 100

print(f"\nImprovement over baseline:")
print(f"  F1:       {baseline_f1:.4f} → {tuned_f1:.4f}  ({improvement_f1:+.1f}%)")
print(f"  Accuracy: {baseline_acc:.4f} → {tuned_acc:.4f}  ({improvement_acc:+.1f}%)")

print("\nPer-class report (tuned model):")
print(classification_report(y_test, best_pred, target_names=class_names))


# ── Step 4: Final cross-val on best estimator ─────────────────
print("=" * 60)
print("STEP 4: FINAL CROSS-VALIDATION")
print("=" * 60)

final_cv_scores = cross_val_score(
    grid_search.best_estimator_,
    X, y,          # use ALL data for final CV estimate
    cv=StratifiedKFold(n_splits=10, shuffle=True, random_state=42),
    scoring="f1_macro",
)

print(f"10-fold CV F1 scores: {final_cv_scores.round(4)}")
print(f"Mean ± std: {final_cv_scores.mean():.4f} ± {final_cv_scores.std():.4f}")


# ── Assertions ────────────────────────────────────────────────
assert baseline_acc >= 0.90, f"Baseline accuracy should be ≥ 0.90, got {baseline_acc:.4f}"
assert baseline_f1  >= 0.90, f"Baseline F1 should be ≥ 0.90, got {baseline_f1:.4f}"
assert tuned_acc    >= 0.90, f"Tuned accuracy should be ≥ 0.90, got {tuned_acc:.4f}"
assert tuned_f1     >= 0.90, f"Tuned F1 should be ≥ 0.90, got {tuned_f1:.4f}"
assert grid_search.best_score_ >= 0.90, "Best CV score should be ≥ 0.90"
assert len(grid_search.cv_results_["params"]) == total_combinations, \
    f"Expected {total_combinations} grid combinations"
assert final_cv_scores.mean() >= 0.90, f"Final CV mean should be ≥ 0.90"

# Tuned model must be as good as or better than baseline
assert tuned_f1 >= baseline_f1 - 0.02, \
    f"Tuned F1 ({tuned_f1:.4f}) should not be more than 2% below baseline ({baseline_f1:.4f})"

print("\nAll assertions passed! ✓")
print(f"GridSearchCV improved F1 by {improvement_f1:+.1f}%")
