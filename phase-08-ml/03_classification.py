"""
Phase 8 — Lesson 3: Classification Algorithms

Train 6 classifiers on the same dataset and compare them.
Each has different strengths — no single best algorithm.

Algorithms covered:
  1. Logistic Regression     — linear, fast, interpretable
  2. Decision Tree           — tree-based, visualizable, no scaling needed
  3. Random Forest           — ensemble of trees, robust
  4. SVM                     — good for high-dimensional, small datasets
  5. K-Nearest Neighbors     — instance-based, no training needed
  6. Naive Bayes             — fastest, great for text classification

Run: python 03_classification.py
"""
import numpy as np
from sklearn.datasets import make_classification, load_breast_cancer
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, roc_auc_score, classification_report)

# ── 1. Dataset: Breast Cancer (binary classification) ─────────
print("=" * 60)
print("DATASET: BREAST CANCER (binary classification)")
print("=" * 60)

data = load_breast_cancer()
X, y = data.data, data.target

print(f"Shape: {X.shape}  ({X.shape[0]} samples × {X.shape[1]} features)")
print(f"Classes: {data.target_names.tolist()}")
print(f"Class distribution: {dict(zip(*np.unique(y, return_counts=True)))}")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled  = scaler.transform(X_test)

print(f"\nTrain: {X_train.shape[0]}  Test: {X_test.shape[0]}")


# ── 2. Logistic Regression ────────────────────────────────────
print("\n" + "=" * 60)
print("1. LOGISTIC REGRESSION")
print("=" * 60)

lr_explanation = """
How it works:
  Learns a linear decision boundary: P(class=1) = sigmoid(w·X + b)
  sigmoid maps any value to [0,1] (a probability)

Strengths:
  + Fast training and inference
  + Highly interpretable: each feature weight has clear meaning
  + Probability outputs
  + Works well when relationship IS linear
  + Less prone to overfitting with regularization (C param)

Weaknesses:
  - Assumes linear decision boundary (fails on XOR-like problems)
  - Feature engineering required for non-linear patterns
  - Multicollinearity can distort weights

Hyperparameters:
  C: regularization inverse strength. C=small → heavy regularization
  penalty: 'l1' (sparse), 'l2' (default), 'elasticnet'
  max_iter: convergence iterations
"""
print(lr_explanation)

lr = LogisticRegression(C=1.0, max_iter=1000, random_state=42)
lr.fit(X_train_scaled, y_train)
lr_pred = lr.predict(X_test_scaled)
lr_prob = lr.predict_proba(X_test_scaled)[:, 1]

print(f"  Accuracy: {accuracy_score(y_test, lr_pred):.4f}")
print(f"  F1:       {f1_score(y_test, lr_pred):.4f}")
print(f"  ROC-AUC:  {roc_auc_score(y_test, lr_prob):.4f}")


# ── 3. Decision Tree ──────────────────────────────────────────
print("\n" + "=" * 60)
print("2. DECISION TREE")
print("=" * 60)

dt_explanation = """
How it works:
  Recursively splits data based on feature thresholds.
  At each node: "If feature X < threshold, go left; else right"
  Leaf nodes contain the final prediction.

  Splitting criteria:
    - Gini impurity: measures how often a random sample would be misclassified
    - Information gain (entropy): how much uncertainty is reduced

Strengths:
  + No feature scaling needed
  + Very interpretable — you can read the tree
  + Handles non-linear relationships naturally
  + Feature importance built-in

Weaknesses:
  - Prone to overfitting (deep trees memorize training data)
  - Unstable: small data change → very different tree
  - Generally worse accuracy than ensembles

Key hyperparameters:
  max_depth: limits tree depth (primary regularization)
  min_samples_split: min samples to create a split
  min_samples_leaf: min samples in leaf node
"""
print(dt_explanation)

dt = DecisionTreeClassifier(max_depth=5, random_state=42)
dt.fit(X_train, y_train)   # no scaling needed for trees!
dt_pred = dt.predict(X_test)

print(f"  Accuracy: {accuracy_score(y_test, dt_pred):.4f}")
print(f"  F1:       {f1_score(y_test, dt_pred):.4f}")
print(f"  Tree depth: {dt.get_depth()}")
print(f"  Leaf nodes: {dt.get_n_leaves()}")

# Feature importance
top5 = np.argsort(dt.feature_importances_)[-5:][::-1]
print(f"\n  Top 5 features by importance:")
for i in top5:
    print(f"    {data.feature_names[i]:30s}: {dt.feature_importances_[i]:.4f}")


# ── 4. Random Forest ──────────────────────────────────────────
print("\n" + "=" * 60)
print("3. RANDOM FOREST")
print("=" * 60)

rf_explanation = """
How it works:
  Builds N decision trees, each:
    1. Trained on a RANDOM SUBSET of data (bootstrap sampling)
    2. Using a RANDOM SUBSET of features at each split

  Prediction = majority vote across all trees (classification)
              or average (regression)

  This randomness = "decorrelated trees" → they make DIFFERENT errors
  Averaging uncorrelated errors → lower variance than any single tree

Strengths:
  + Usually outperforms single decision tree
  + Robust to outliers
  + Built-in feature importance
  + Handles missing values (with imputation)
  + Rarely needs tuning to get good results

Weaknesses:
  - Slower than single tree (N trees to train)
  - Less interpretable than single tree
  - Needs more memory

Key hyperparameters:
  n_estimators: number of trees (more = better, diminishing returns)
  max_depth: tree depth (still important, but forest is more forgiving)
  max_features: features to consider at each split ('sqrt' or 'log2')
"""
print(rf_explanation)

rf = RandomForestClassifier(n_estimators=100, max_depth=None, random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)   # no scaling needed
rf_pred = rf.predict(X_test)
rf_prob = rf.predict_proba(X_test)[:, 1]

print(f"  Accuracy: {accuracy_score(y_test, rf_pred):.4f}")
print(f"  F1:       {f1_score(y_test, rf_pred):.4f}")
print(f"  ROC-AUC:  {roc_auc_score(y_test, rf_prob):.4f}")


# ── 5. SVM ────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("4. SUPPORT VECTOR MACHINE (SVM)")
print("=" * 60)

svm_explanation = """
How it works:
  Finds the hyperplane that MAXIMIZES MARGIN between classes.
  Margin = distance from hyperplane to nearest samples (support vectors).

  Kernel trick: maps data to higher dimensions where a linear boundary works.
    - linear: fast, for linearly separable data
    - rbf (default): Gaussian kernel, good for most cases
    - poly: polynomial features implicitly

Strengths:
  + Excellent for HIGH-dimensional data (text, genomics)
  + Works well on SMALL datasets
  + Memory efficient (only support vectors matter)

Weaknesses:
  - Slow on large datasets (O(n²) to O(n³) training)
  - Needs feature scaling
  - No native probability output (use probability=True for Platt scaling)
  - Hard to interpret

Key hyperparameters:
  C: regularization (low C → wider margin, more misclassifications allowed)
  kernel: 'linear', 'rbf', 'poly', 'sigmoid'
  gamma: kernel bandwidth for rbf/poly ('scale' or float)
"""
print(svm_explanation)

svm = SVC(kernel="rbf", C=1.0, probability=True, random_state=42)
svm.fit(X_train_scaled, y_train)
svm_pred = svm.predict(X_test_scaled)
svm_prob = svm.predict_proba(X_test_scaled)[:, 1]

print(f"  Accuracy: {accuracy_score(y_test, svm_pred):.4f}")
print(f"  F1:       {f1_score(y_test, svm_pred):.4f}")
print(f"  ROC-AUC:  {roc_auc_score(y_test, svm_prob):.4f}")


# ── 6. KNN ────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("5. K-NEAREST NEIGHBORS (KNN)")
print("=" * 60)

knn_explanation = """
How it works:
  No training phase! Just stores the data.
  For each prediction:
    1. Compute distance to ALL training points
    2. Find K nearest neighbors
    3. Majority vote among neighbors = prediction

  Distance metrics: Euclidean (default), Manhattan, Minkowski

Strengths:
  + No training time (lazy learner)
  + Naturally handles multi-class
  + Simple and interpretable
  + Good baseline to beat

Weaknesses:
  - Slow prediction (computes distances to ALL training points)
  - Bad for high-dimensional data (curse of dimensionality)
  - Sensitive to irrelevant features
  - Must store all training data (high memory)
  - NEEDS feature scaling!

Key hyperparameters:
  n_neighbors (K): larger K → smoother decision boundary (less overfitting)
  weights: 'uniform' (equal vote) or 'distance' (closer = more weight)
  metric: distance function to use
"""
print(knn_explanation)

knn = KNeighborsClassifier(n_neighbors=5, weights="distance")
knn.fit(X_train_scaled, y_train)
knn_pred = knn.predict(X_test_scaled)
knn_prob = knn.predict_proba(X_test_scaled)[:, 1]

print(f"  Accuracy: {accuracy_score(y_test, knn_pred):.4f}")
print(f"  F1:       {f1_score(y_test, knn_pred):.4f}")
print(f"  ROC-AUC:  {roc_auc_score(y_test, knn_prob):.4f}")


# ── 7. Naive Bayes ────────────────────────────────────────────
print("\n" + "=" * 60)
print("6. GAUSSIAN NAIVE BAYES")
print("=" * 60)

nb_explanation = """
How it works:
  Uses Bayes' theorem to compute P(class | features).

  "Naive" assumption: features are INDEPENDENT given the class.
  (Almost never true, but often works well in practice!)

  P(class | X) ∝ P(class) × Π P(Xi | class)

  GaussianNB: assumes features are normally distributed per class
  MultinomialNB: for count data (word frequencies in text)
  BernoulliNB: for binary features

Strengths:
  + FASTEST algorithm to train
  + Works with tiny datasets
  + Excellent for text classification (spam filter!)
  + Handles missing values naturally
  + Returns calibrated probabilities

Weaknesses:
  - Independence assumption often violated
  - Generally lower accuracy than tree-based methods
  - Bad at learning feature interactions

Common use: spam filtering, document classification, real-time predictions
"""
print(nb_explanation)

nb = GaussianNB()
nb.fit(X_train, y_train)   # no scaling needed (works on raw distributions)
nb_pred = nb.predict(X_test)
nb_prob = nb.predict_proba(X_test)[:, 1]

print(f"  Accuracy: {accuracy_score(y_test, nb_pred):.4f}")
print(f"  F1:       {f1_score(y_test, nb_pred):.4f}")
print(f"  ROC-AUC:  {roc_auc_score(y_test, nb_prob):.4f}")


# ── 8. Side-by-side comparison ────────────────────────────────
print("\n" + "=" * 60)
print("ALGORITHM COMPARISON")
print("=" * 60)

results = [
    ("Logistic Regression", lr, X_test_scaled, lr_pred, lr_prob),
    ("Decision Tree",       dt, X_test,         dt_pred, dt.predict_proba(X_test)[:,1]),
    ("Random Forest",       rf, X_test,         rf_pred, rf_prob),
    ("SVM",                 svm, X_test_scaled, svm_pred, svm_prob),
    ("KNN",                 knn, X_test_scaled, knn_pred, knn_prob),
    ("Naive Bayes",         nb, X_test,         nb_pred, nb_prob),
]

header = f"{'Algorithm':<22} {'Accuracy':>9} {'F1':>8} {'ROC-AUC':>9}"
print(header)
print("-" * 52)
for name, model, X_eval, preds, probs in results:
    acc = accuracy_score(y_test, preds)
    f1  = f1_score(y_test, preds)
    auc = roc_auc_score(y_test, probs)
    print(f"  {name:<20} {acc:>9.4f} {f1:>8.4f} {auc:>9.4f}")

print("""
Summary of when to use each:
  Logistic Regression: interpretability, fast baseline, linear-ish data
  Decision Tree:       need to explain every decision, rules-based output
  Random Forest:       best general-purpose, robust, high accuracy
  SVM:                 high-dimensional, small datasets, text features
  KNN:                 non-parametric baseline, simple recommendation
  Naive Bayes:         text classification, real-time, tiny datasets
""")

print("Lesson 3 complete — run lesson 4 for regression algorithms!")
