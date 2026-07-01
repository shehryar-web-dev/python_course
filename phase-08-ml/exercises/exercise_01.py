"""
Exercise 01 — Train a Decision Tree and Interpret It

Goal:
  1. Load the Iris dataset
  2. Train a DecisionTreeClassifier with max_depth=3
  3. Compute accuracy, precision, recall, and F1 per class
  4. Print the decision rules in human-readable form
  5. Find which feature is most important

Run: python exercise_01.py
All assertions must pass.
"""
import numpy as np
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.metrics import (accuracy_score, precision_score,
                              recall_score, f1_score, classification_report)

iris = load_iris()
X, y = iris.data, iris.target
feature_names = iris.feature_names
class_names = iris.target_names.tolist()

# ── Your task ─────────────────────────────────────────────────
# 1. Split: 80% train, 20% test, stratified, random_state=42
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 2. Train a DecisionTreeClassifier with max_depth=3, random_state=42
dt = DecisionTreeClassifier(max_depth=3, random_state=42)
dt.fit(X_train, y_train)

# 3. Predict on test set
y_pred = dt.predict(X_test)

# 4. Compute metrics
accuracy  = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred, average="macro")
recall    = recall_score(y_test, y_pred, average="macro")
f1        = f1_score(y_test, y_pred, average="macro")

print("=" * 50)
print("DECISION TREE METRICS")
print("=" * 50)
print(f"Accuracy:  {accuracy:.4f}")
print(f"Precision: {precision:.4f}  (macro avg)")
print(f"Recall:    {recall:.4f}  (macro avg)")
print(f"F1:        {f1:.4f}  (macro avg)")

# 5. Print per-class report
print("\nDetailed classification report:")
print(classification_report(y_test, y_pred, target_names=class_names))

# 6. Print decision tree rules
print("=" * 50)
print("DECISION RULES (max_depth=3)")
print("=" * 50)
tree_rules = export_text(dt, feature_names=list(feature_names))
print(tree_rules)

# 7. Most important feature
importances = dt.feature_importances_
top_feature_idx = np.argmax(importances)
top_feature_name = feature_names[top_feature_idx]
top_importance = importances[top_feature_idx]

print("Feature importances:")
for name, imp in sorted(zip(feature_names, importances), key=lambda x: x[1], reverse=True):
    bar = "█" * int(imp * 40)
    print(f"  {name:<30}: {imp:.4f}  {bar}")

print(f"\nMost important feature: '{top_feature_name}' ({top_importance:.4f})")

# ── Assertions ────────────────────────────────────────────────
assert accuracy >= 0.93, f"Expected accuracy ≥ 0.93, got {accuracy:.4f}"
assert f1 >= 0.93, f"Expected F1 ≥ 0.93, got {f1:.4f}"
assert top_feature_idx in [2, 3], f"Top feature should be petal length or width, got index {top_feature_idx}"
assert dt.get_depth() <= 3, "Tree should not exceed max_depth=3"
assert len(y_pred) == len(y_test), "Predictions should match test set length"
assert len(dt.feature_importances_) == 4, "Should have importance for all 4 features"
assert abs(dt.feature_importances_.sum() - 1.0) < 1e-9, "Importances must sum to 1.0"

print("\nAll assertions passed! ✓")
print(f"  Accuracy: {accuracy:.4f} (>= 0.93 required)")
print(f"  F1:       {f1:.4f} (>= 0.93 required)")
print(f"  Top feature index: {top_feature_idx} (petal measurement)")
