"""
Phase 8 — Lesson 5: Pipelines, Cross-Validation & Hyperparameter Tuning

The production ML workflow:
  1. Build a Pipeline (preprocessing + model, no leakage)
  2. Cross-validate (honest evaluation)
  3. Tune hyperparameters (GridSearchCV or RandomizedSearchCV)
  4. Save the final model with joblib

JS comparison:
  Pipeline  ≈ Express middleware chain (ordered, composable)
  GridSearchCV ≈ running your test suite across every config combination

Run: python 05_pipelines_and_tuning.py
"""
import numpy as np
import joblib
import os
from sklearn.datasets import load_breast_cancer, make_classification
from sklearn.model_selection import (train_test_split, cross_val_score,
                                      GridSearchCV, RandomizedSearchCV,
                                      StratifiedKFold)
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, accuracy_score, f1_score

# ── 1. Why Pipelines? ─────────────────────────────────────────
print("=" * 60)
print("1. WHY PIPELINES?")
print("=" * 60)

pipeline_explanation = """
Without Pipeline (data leakage bug):

  scaler = StandardScaler()
  scaler.fit(X)                    # ❌ uses ALL data including test set!
  X_scaled = scaler.transform(X)
  X_train, X_test = train_test_split(X_scaled, ...)
  # The test statistics leaked into training scaling → inflated accuracy

With Pipeline (no leakage):

  pipe = Pipeline([
      ("scaler", StandardScaler()),
      ("model",  LogisticRegression()),
  ])
  pipe.fit(X_train, y_train)       # ✅ scaler.fit only sees X_train
  pipe.predict(X_test)             # ✅ scaler.transform uses train stats

Pipeline benefits:
  1. No data leakage — fit/transform cascade correctly
  2. One object to cross-validate and tune
  3. One object to save/load
  4. Prevents "fit before transform" mistakes
  5. Works with GridSearchCV out of the box

JS comparison:
  Pipeline is like Express router middleware — each step receives
  the output of the previous step, and the chain runs in order.
"""
print(pipeline_explanation)

# ── 2. Build a Pipeline ───────────────────────────────────────
print("=" * 60)
print("2. BUILDING A PIPELINE")
print("=" * 60)

data = load_breast_cancer()
X, y = data.data, data.target

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Pipeline: steps are (name, estimator) tuples
pipe = Pipeline([
    ("imputer", SimpleImputer(strategy="mean")),   # handle missing values
    ("scaler",  StandardScaler()),                  # standardize features
    ("model",   LogisticRegression(max_iter=1000, random_state=42)),
])

print("Pipeline steps:")
for step_name, step in pipe.steps:
    print(f"  {step_name}: {type(step).__name__}")

pipe.fit(X_train, y_train)
y_pred = pipe.predict(X_test)
print(f"\nPipeline accuracy: {accuracy_score(y_test, y_pred):.4f}")

# Access intermediate steps
print(f"\nScaler mean (first 3 features): {pipe['scaler'].mean_[:3].round(4)}")
print(f"These are the TRAINING SET means (no test leakage)")


# ── 3. Cross-Validation ───────────────────────────────────────
print("\n" + "=" * 60)
print("3. CROSS-VALIDATION")
print("=" * 60)

cv_explanation = """
Problem with single train/test split:
  Results depend on WHICH samples ended up in test set.
  You might get lucky (high acc) or unlucky (low acc).
  A different random_state = different answer.

K-fold cross-validation:
  Split data into K folds.
  Train on K-1 folds, test on remaining fold.
  Repeat K times, each fold is the test set once.
  Final score = average of K scores.

  Result: K honest estimates of generalization performance.
  Less variance than single split.

StratifiedKFold (for classification):
  Ensures each fold has the same class distribution.
  Always use this instead of KFold for classification tasks.

Typical K values: 5 (fast) or 10 (more stable)
"""
print(cv_explanation)

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(pipe, X, y, cv=cv, scoring="accuracy")

print(f"5-fold CV scores: {scores.round(4)}")
print(f"Mean accuracy:    {scores.mean():.4f} ± {scores.std():.4f}")
print(f"  (± shows stability — lower std = more consistent model)")

# Compare with single split
single_score = accuracy_score(y_test, y_pred)
print(f"\nSingle test split: {single_score:.4f}  (could be higher or lower by luck)")


# ── 4. GridSearchCV ───────────────────────────────────────────
print("\n" + "=" * 60)
print("4. HYPERPARAMETER TUNING — GRIDSEARCHCV")
print("=" * 60)

grid_explanation = """
Hyperparameters: settings you choose BEFORE training.
  (vs parameters like weights, which are LEARNED during training)
  Examples: C, max_depth, n_estimators, learning_rate, kernel

GridSearchCV:
  Tries every combination in a grid of hyperparameter values.
  For each combination, runs K-fold CV.
  Finds the combination with the best CV score.

  Naming convention for Pipeline params: "stepname__param"
  e.g., "model__C" to tune the C param of the "model" step

Cost: if you have N combinations and K folds → N×K model fits
      Be careful with large grids!
"""
print(grid_explanation)

# Parameter grid for Pipeline
param_grid = {
    "model__C":        [0.01, 0.1, 1.0, 10.0, 100.0],
    "model__penalty":  ["l1", "l2"],
    "model__solver":   ["liblinear"],   # solver that supports both l1 and l2
}

print(f"Grid size: {5 * 2 * 1} combinations × 5 folds = {5*2*1*5} fits")

pipe_lr = Pipeline([
    ("scaler", StandardScaler()),
    ("model",  LogisticRegression(max_iter=1000, random_state=42)),
])

grid_search = GridSearchCV(
    pipe_lr,
    param_grid,
    cv=5,
    scoring="accuracy",
    n_jobs=-1,       # use all CPU cores
    verbose=0,
    refit=True,      # refit best model on full training data (default True)
)

grid_search.fit(X_train, y_train)

print(f"\nBest params:   {grid_search.best_params_}")
print(f"Best CV score: {grid_search.best_score_:.4f}")

# Evaluate on test set with best model
best_pred = grid_search.predict(X_test)
print(f"Test accuracy: {accuracy_score(y_test, best_pred):.4f}")


# ── 5. RandomizedSearchCV ─────────────────────────────────────
print("\n" + "=" * 60)
print("5. RANDOMIZED SEARCH — FASTER TUNING")
print("=" * 60)

random_explanation = """
GridSearchCV: tries EVERY combination (exhaustive, slow for large grids)
RandomizedSearchCV: samples N_ITER random combinations (fast)

When to use RandomizedSearchCV:
  - Many hyperparameters (3+)
  - Wide ranges
  - Limited compute budget

A study by Bergstra & Bengio (2012) showed random search finds
good hyperparameters as fast or faster than grid search in practice.
"""
print(random_explanation)

from scipy.stats import randint, uniform

rf_pipe = Pipeline([
    ("imputer", SimpleImputer(strategy="mean")),
    ("model",   RandomForestClassifier(random_state=42, n_jobs=-1)),
])

# Distributions to sample from (not just discrete values)
param_dist = {
    "model__n_estimators":  randint(50, 500),     # random int between 50-500
    "model__max_depth":     [None, 5, 10, 15, 20],
    "model__max_features":  ["sqrt", "log2"],
    "model__min_samples_split": randint(2, 20),
}

random_search = RandomizedSearchCV(
    rf_pipe,
    param_distributions=param_dist,
    n_iter=20,        # try 20 random combinations
    cv=3,             # 3-fold CV (faster than 5-fold for demo)
    scoring="f1",
    random_state=42,
    n_jobs=-1,
)

random_search.fit(X_train, y_train)
rs_pred = random_search.predict(X_test)

print(f"Best params: {random_search.best_params_}")
print(f"Best CV F1:  {random_search.best_score_:.4f}")
print(f"Test F1:     {f1_score(y_test, rs_pred):.4f}")


# ── 6. Save and load models with joblib ───────────────────────
print("\n" + "=" * 60)
print("6. SAVING AND LOADING MODELS — JOBLIB")
print("=" * 60)

joblib_explanation = """
joblib: serializes Python objects (including fitted sklearn models).
  Like JSON.stringify/parse but for Python objects.

  joblib.dump(model, "model.pkl")   # save
  model = joblib.load("model.pkl")  # load

Why joblib over pickle?
  - Faster for large numpy arrays (memmapping)
  - Better compression
  - sklearn officially recommends it

What gets saved:
  - The entire Pipeline (scaler, imputer, model)
  - All learned parameters (weights, mean/std from scaler, etc.)
  - Does NOT save the training data

Best practice: save EXACTLY what you used in production
  (the full Pipeline, not just the model)
"""
print(joblib_explanation)

model_path = "breast_cancer_model.pkl"
best_pipeline = random_search.best_estimator_

joblib.dump(best_pipeline, model_path)
print(f"Model saved to: {model_path}")

# Load and verify
loaded_model = joblib.load(model_path)
loaded_pred = loaded_model.predict(X_test)

assert np.array_equal(rs_pred, loaded_pred), "Loaded model must predict identically!"
print(f"Loaded model predictions match original ✓")
print(f"Test accuracy with loaded model: {accuracy_score(y_test, loaded_pred):.4f}")

os.remove(model_path)  # cleanup
print(f"Cleaned up {model_path}")


# ── 7. Complete tuning workflow ───────────────────────────────
print("\n" + "=" * 60)
print("7. PRODUCTION WORKFLOW — END TO END")
print("=" * 60)

workflow = """
The complete ML workflow:

  1. Split data (keep test set locked away)
     X_train, X_test, y_train, y_test = train_test_split(...)

  2. Build a Pipeline (never raw preprocessing steps)
     pipe = Pipeline([("scaler", ...), ("model", ...)])

  3. Cross-validate to get an honest estimate BEFORE tuning
     scores = cross_val_score(pipe, X_train, y_train, cv=5)

  4. Tune hyperparameters using ONLY the training set
     grid = GridSearchCV(pipe, param_grid, cv=5)
     grid.fit(X_train, y_train)

  5. Evaluate on test set ONCE (final report)
     y_pred = grid.predict(X_test)
     print(classification_report(y_test, y_pred))

  6. Save the best Pipeline
     joblib.dump(grid.best_estimator_, "model.pkl")

  7. In production: load and predict
     model = joblib.load("model.pkl")
     model.predict(new_data)  # new_data needs same features as X_train

Key rules:
  - NEVER fit on test data
  - NEVER look at test set before final evaluation
  - ALWAYS use a Pipeline when preprocessing is involved
  - ALWAYS cross-validate (single split is not enough)
  - SAVE the full Pipeline, not just the model weights
"""
print(workflow)
print("Lesson 5 complete — now run the project: python project/spam_classifier.py!")
