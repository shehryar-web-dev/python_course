"""
Phase 8 — Lesson 4: Regression Algorithms

Classification → predict a category
Regression → predict a continuous number (price, temperature, etc.)

Algorithms covered:
  1. Linear Regression           — the foundation
  2. Ridge Regression (L2)       — regularized linear
  3. Lasso Regression (L1)       — feature selection via regularization
  4. Elastic Net                 — L1 + L2 combined
  5. Polynomial Regression       — non-linear with linear machinery
  6. Evaluation metrics          — RMSE, MAE, R²

Run: python 04_regression.py
"""
import numpy as np
from sklearn.datasets import fetch_california_housing
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.linear_model import LinearRegression, Ridge, Lasso, ElasticNet
from sklearn.pipeline import make_pipeline
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

rng = np.random.default_rng(42)

# ── 1. Regression metrics ─────────────────────────────────────
print("=" * 60)
print("1. REGRESSION EVALUATION METRICS")
print("=" * 60)

metrics_explanation = """
MAE — Mean Absolute Error
  Average of |y - ŷ|
  Intuitive: "on average, predictions are off by X units"
  Less sensitive to outliers

MSE — Mean Squared Error
  Average of (y - ŷ)²
  Penalizes large errors more heavily (squaring)
  In units² — not directly interpretable

RMSE — Root Mean Squared Error
  √MSE
  Same units as target variable — interpretable
  Standard metric for regression

R² (R-squared) — Coefficient of Determination
  Range: (-∞, 1]  (1.0 = perfect, 0 = predicting mean, <0 = worse than mean)
  "What fraction of variance in y is explained by the model?"
  Allows comparing across datasets (unlike RMSE)
"""
print(metrics_explanation)

def regression_metrics(y_true, y_pred, label=""):
    mae  = mean_absolute_error(y_true, y_pred)
    rmse = mean_squared_error(y_true, y_pred, squared=False) if hasattr(mean_squared_error, "__call__") else np.sqrt(mean_squared_error(y_true, y_pred))
    r2   = r2_score(y_true, y_pred)
    if label:
        print(f"  {label:<25}: MAE={mae:.4f}  RMSE={rmse:.4f}  R²={r2:.4f}")
    return {"mae": mae, "rmse": rmse, "r2": r2}

# Quick demo
y_true = np.array([3.0, -0.5, 2.0, 7.0, 1.0])
y_good = np.array([2.9, -0.4, 2.1, 6.8, 1.1])
y_bad  = np.array([2.0,  1.0, 0.5, 4.0, 3.0])

print("Perfect prediction vs bad prediction:")
regression_metrics(y_true, y_good, "good predictions")
regression_metrics(y_true, y_bad,  "bad predictions")


# ── 2. Dataset: California Housing ───────────────────────────
print("\n" + "=" * 60)
print("2. DATASET: CALIFORNIA HOUSING PRICES")
print("=" * 60)

housing = fetch_california_housing()
X, y = housing.data, housing.target

print(f"Shape: {X.shape}")
print(f"Target: median house price in $100K")
print(f"Features: {housing.feature_names}")
print(f"Price range: ${y.min()*100:.0f}K — ${y.max()*100:.0f}K")
print(f"Mean price: ${y.mean()*100:.0f}K")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s  = scaler.transform(X_test)


# ── 3. Linear Regression ──────────────────────────────────────
print("\n" + "=" * 60)
print("3. LINEAR REGRESSION")
print("=" * 60)

lr_explanation = """
The most fundamental model: ŷ = w·X + b

Finds weights w that minimize MSE using OLS (ordinary least squares)
or gradient descent (sklearn uses OLS for small data).

Strengths:
  + Extremely interpretable — each weight = effect of that feature
  + Fast
  + Great baseline
  + Works when relationship is truly linear

Weaknesses:
  - Assumes LINEAR relationship between features and target
  - Sensitive to multicollinearity (correlated features)
  - Sensitive to outliers (MSE penalizes them heavily)

Weight interpretation:
  If MedInc weight = 0.5 and MedInc is scaled, then one std increase
  in MedInc → predicted price increases by 0.5 (in $100K units)
"""
print(lr_explanation)

lr = LinearRegression()
lr.fit(X_train_s, y_train)
lr_pred = lr.predict(X_test_s)
regression_metrics(y_test, lr_pred, "Linear Regression")

print(f"\n  Feature weights:")
for name, w in sorted(zip(housing.feature_names, lr.coef_), key=lambda x: abs(x[1]), reverse=True):
    print(f"    {name:<12}: {w:+.4f}")


# ── 4. Ridge Regression (L2 Regularization) ──────────────────
print("\n" + "=" * 60)
print("4. RIDGE REGRESSION (L2 REGULARIZATION)")
print("=" * 60)

ridge_explanation = """
Same as linear regression but adds a penalty for large weights:

  Loss = MSE + alpha × Σ w²

  alpha=0: identical to linear regression
  alpha→∞: all weights → 0 (predicts only the mean)

Effect: SHRINKS all weights toward zero, but none become exactly zero.

Use when:
  + You have many features, some correlated
  + You suspect multicollinearity
  + You want to reduce overfitting without removing features

Ridge is the DEFAULT choice when regularization is needed.
"""
print(ridge_explanation)

for alpha in [0.01, 0.1, 1.0, 10.0, 100.0]:
    ridge = Ridge(alpha=alpha)
    ridge.fit(X_train_s, y_train)
    pred = ridge.predict(X_test_s)
    m = regression_metrics(y_test, pred, f"Ridge(alpha={alpha})")


# ── 5. Lasso Regression (L1 Regularization) ──────────────────
print("\n" + "=" * 60)
print("5. LASSO REGRESSION (L1 REGULARIZATION)")
print("=" * 60)

lasso_explanation = """
Same penalty idea but uses absolute values:

  Loss = MSE + alpha × Σ |w|

Effect: DRIVES many weights to EXACTLY ZERO.
This is automatic feature selection — Lasso removes irrelevant features.

Use when:
  + You suspect many features are irrelevant
  + You want a sparse model (few non-zero weights)
  + Interpretability is critical (only a few features matter)

Note: Lasso struggles when features are highly correlated.
"""
print(lasso_explanation)

lasso_results = []
for alpha in [0.001, 0.01, 0.1, 1.0]:
    lasso = Lasso(alpha=alpha, max_iter=10000)
    lasso.fit(X_train_s, y_train)
    pred = lasso.predict(X_test_s)
    n_nonzero = np.sum(lasso.coef_ != 0)
    m = regression_metrics(y_test, pred, f"Lasso(alpha={alpha})")
    print(f"    → Non-zero weights: {n_nonzero}/{X_train_s.shape[1]}")


# ── 6. Elastic Net ────────────────────────────────────────────
print("\n" + "=" * 60)
print("6. ELASTIC NET (L1 + L2 COMBINED)")
print("=" * 60)

enet_explanation = """
Combines Ridge (L2) and Lasso (L1):

  Loss = MSE + alpha × l1_ratio × Σ|w| + alpha × (1-l1_ratio)/2 × Σw²

  l1_ratio=0: pure Ridge
  l1_ratio=1: pure Lasso
  l1_ratio=0.5: equal mix (default)

Best of both worlds: feature selection (L1) + handles correlated features (L2)
Good default when you don't know which regularization to use.
"""
print(enet_explanation)

enet = ElasticNet(alpha=0.1, l1_ratio=0.5, max_iter=10000)
enet.fit(X_train_s, y_train)
en_pred = enet.predict(X_test_s)
n_nonzero = np.sum(enet.coef_ != 0)
regression_metrics(y_test, en_pred, f"ElasticNet(a=0.1, l1=0.5)")
print(f"    → Non-zero weights: {n_nonzero}/{X_train_s.shape[1]}")


# ── 7. Polynomial Regression ──────────────────────────────────
print("\n" + "=" * 60)
print("7. POLYNOMIAL REGRESSION")
print("=" * 60)

poly_explanation = """
Non-linear relationships with linear machinery.

Idea: add polynomial and interaction features to X, then run linear regression.
  Original: [x1, x2]
  Degree=2: [1, x1, x2, x1², x1·x2, x2²]

PolynomialFeatures + LinearRegression is identical to a polynomial model.
Use in a Pipeline so the same polynomial transform applies to test data.

⚠️  Feature count grows fast:
  n features, degree 2: n(n+3)/2 + 1 new features
  With 8 features, degree 3: hundreds of features → overfitting risk!
"""
print(poly_explanation)

for degree in [1, 2, 3]:
    model = make_pipeline(PolynomialFeatures(degree), LinearRegression())
    model.fit(X_train_s, y_train)
    pred = model.predict(X_test_s)
    n_features = model[0].n_output_features_
    regression_metrics(y_test, pred, f"Polynomial(degree={degree})")
    print(f"    → Features: {X_train_s.shape[1]} → {n_features}")


# ── 8. Final comparison ───────────────────────────────────────
print("\n" + "=" * 60)
print("FINAL COMPARISON")
print("=" * 60)

models = [
    ("Linear Regression",        LinearRegression(),                         X_train_s, X_test_s),
    ("Ridge(alpha=1)",           Ridge(alpha=1.0),                           X_train_s, X_test_s),
    ("Lasso(alpha=0.01)",        Lasso(alpha=0.01, max_iter=10000),          X_train_s, X_test_s),
    ("ElasticNet(a=0.1)",        ElasticNet(alpha=0.1, max_iter=10000),      X_train_s, X_test_s),
    ("Polynomial(degree=2)+LR",  make_pipeline(PolynomialFeatures(2), LinearRegression()), X_train_s, X_test_s),
]

print(f"{'Model':<28} {'MAE':>7} {'RMSE':>7} {'R²':>7}")
print("-" * 53)
for name, model, Xtr, Xte in models:
    model.fit(Xtr, y_train)
    pred = model.predict(Xte)
    mae  = mean_absolute_error(y_test, pred)
    rmse = np.sqrt(mean_squared_error(y_test, pred))
    r2   = r2_score(y_test, pred)
    print(f"  {name:<26} {mae:>7.4f} {rmse:>7.4f} {r2:>7.4f}")

print("""
Key takeaways:
  - Start with Linear Regression as your baseline
  - Ridge is almost always better than unregularized linear regression
  - Lasso for feature selection (sparse data, interpretability)
  - Elastic Net when you don't know which to pick
  - Polynomial: powerful but watch for overfitting — always cross-validate
  - For non-linear regression, Random Forest / Gradient Boosting usually beats polynomial
""")

print("Lesson 4 complete — run lesson 5 for pipelines and hyperparameter tuning!")
