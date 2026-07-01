"""
Phase 7 — Lesson 2: NumPy Advanced

Topics: broadcasting, reshape, linear algebra, fancy indexing,
        stacking, masking, and patterns used in ML pipelines.
"""
import numpy as np

rng = np.random.default_rng(seed=42)

# ── 1. Broadcasting ───────────────────────────────────────────
print("=" * 60)
print("1. BROADCASTING")
print("=" * 60)

broadcasting_explanation = """
Broadcasting: NumPy can operate on arrays of different shapes
by "stretching" the smaller array to match the larger one.

Rules (applied dimension by dimension from right):
  1. If arrays have different ndim, prepend 1s to the smaller shape
  2. Dimensions of size 1 are stretched to match the other
  3. If dimensions differ and neither is 1 → error

Example:
  (3, 3) + (3,)    → OK  (3,) becomes (1,3) → (3,3)
  (3, 1) + (1, 4)  → OK  result is (3, 4)
  (3, 3) + (2,)    → ERROR — can't broadcast 3 and 2
"""
print(broadcasting_explanation)

# Scalar broadcast (trivial)
a = np.array([1, 2, 3])
print(f"[1,2,3] + 10 = {a + 10}")

# 1D broadcast over 2D — add a row vector to each row of a matrix
matrix = np.array([[1, 2, 3],
                   [4, 5, 6],
                   [7, 8, 9]])   # shape (3,3)
row    = np.array([10, 20, 30])  # shape (3,) → broadcast to (3,3)

print(f"\nmatrix + row_vector:\n{matrix + row}")

# Column broadcast — subtract column means from each column
col_means = matrix.mean(axis=0)          # shape (3,) — mean of each column
normalized = matrix - col_means          # broadcasts along axis=0
print(f"\nColumn means:   {col_means}")
print(f"Column-normalized:\n{normalized}")

# Real ML use case: normalize features (zero mean, unit variance)
X = rng.normal(0, 5, size=(100, 4))      # 100 samples, 4 features
X_mean = X.mean(axis=0)                  # shape (4,)
X_std  = X.std(axis=0)                   # shape (4,)
X_norm = (X - X_mean) / X_std            # broadcasting — shape (100,4)
print(f"\nX_norm mean per feature: {X_norm.mean(axis=0).round(10)}")  # ≈ 0
print(f"X_norm std  per feature: {X_norm.std(axis=0).round(3)}")      # ≈ 1


# ── 2. Reshape, ravel, transpose ─────────────────────────────
print("\n" + "=" * 60)
print("2. RESHAPE / TRANSPOSE")
print("=" * 60)

a = np.arange(12)                  # [0, 1, 2, ..., 11]
print(f"Original: {a}  shape={a.shape}")

m = a.reshape(3, 4)                # 3 rows, 4 cols — same data, new view
print(f"\nreshape(3,4):\n{m}")

m2 = a.reshape(2, -1)              # -1 means "figure it out" → (2,6)
print(f"\nreshape(2,-1) → shape={m2.shape}:\n{m2}")

print(f"\nTranspose shape: {m.T.shape}")  # (4,3) — rows ↔ cols
print(f"m.T:\n{m.T}")

# ravel vs flatten
flat_view = m.ravel()              # returns a VIEW if possible (no copy)
flat_copy = m.flatten()            # always returns a COPY
print(f"\nravel (view): {flat_view}")

# Adding dimensions — common in ML (batch dimension)
vec = np.array([1, 2, 3])          # shape (3,)
col_vec = vec[:, np.newaxis]       # shape (3, 1) — column vector
row_vec = vec[np.newaxis, :]       # shape (1, 3) — row vector
print(f"\nvec shape:     {vec.shape}")
print(f"col_vec shape: {col_vec.shape}  (needed for column operations)")
print(f"row_vec shape: {row_vec.shape}")

# np.expand_dims — same as [:, np.newaxis] but more readable
batch = np.expand_dims(vec, axis=0)     # (1, 3) — add batch dimension
print(f"expand_dims(vec,0): {batch.shape}")


# ── 3. Stacking and splitting ─────────────────────────────────
print("\n" + "=" * 60)
print("3. STACKING AND SPLITTING")
print("=" * 60)

a = np.array([[1, 2], [3, 4]])
b = np.array([[5, 6], [7, 8]])

print(f"vstack (rows):\n{np.vstack([a, b])}")     # stack vertically
print(f"\nhstack (cols):\n{np.hstack([a, b])}")    # stack horizontally
print(f"\ndstack (depth):\n{np.dstack([a, b]).shape}")  # 3D stack

# concatenate with axis
print(f"\nconcatenate axis=0:\n{np.concatenate([a, b], axis=0)}")  # = vstack
print(f"\nconcatenate axis=1:\n{np.concatenate([a, b], axis=1)}")  # = hstack

# Split
arr = np.arange(12).reshape(3, 4)
parts = np.hsplit(arr, 2)          # split horizontally into 2
print(f"\nOriginal:\n{arr}")
print(f"hsplit into 2: {[p.shape for p in parts]}")

# ML use case: split dataset into train/val/test
data = rng.random((1000, 10))
n_train = int(0.8 * len(data))
n_val   = int(0.1 * len(data))
train, val, test = data[:n_train], data[n_train:n_train+n_val], data[n_train+n_val:]
print(f"\nDataset splits: train={train.shape} val={val.shape} test={test.shape}")


# ── 4. Fancy indexing ─────────────────────────────────────────
print("\n" + "=" * 60)
print("4. FANCY INDEXING")
print("=" * 60)

a = np.array([10, 20, 30, 40, 50])

# Index with an array of indices
idx = np.array([0, 2, 4])
print(f"a[[0,2,4]] = {a[idx]}")       # [10, 30, 50]

# Shuffle using fancy indexing
shuffled_idx = rng.permutation(len(a))
print(f"Shuffled:  {a[shuffled_idx]}")

# 2D fancy indexing
m = np.array([[1,  2,  3],
              [4,  5,  6],
              [7,  8,  9],
              [10, 11, 12]])

rows = np.array([0, 2])
cols = np.array([1, 2])
print(f"\nSelect (0,1) and (2,2): {m[rows, cols]}")  # [2, 9] — paired indexing

# Boolean mask indexing
a = np.array([5, 3, 8, 1, 9, 2, 7])
top3_mask = a >= np.sort(a)[-3]        # top 3 values
print(f"\nTop 3 values: {a[top3_mask]}")


# ── 5. Linear algebra ─────────────────────────────────────────
print("\n" + "=" * 60)
print("5. LINEAR ALGEBRA (np.linalg)")
print("=" * 60)

la_intro = """
NumPy's linalg module is the foundation of ML math:
  - Matrix multiplication: @ operator or np.dot()
  - Solving linear systems (regression)
  - Eigenvalues (PCA)
  - SVD (matrix factorization)
  - Norms (distance metrics)
"""
print(la_intro)

A = np.array([[2, 1],
              [5, 3]])
b = np.array([4, 7])

# Matrix multiplication
B = np.array([[1, 2],
              [3, 4]])
print(f"A @ B (matmul):\n{A @ B}")

# Solve Ax = b (linear system)
x = np.linalg.solve(A, b)
print(f"\nSolve Ax=b: x = {x}")
print(f"Verify A@x = {A @ x} ≈ {b}")

# Determinant and inverse
print(f"\ndet(A)  = {np.linalg.det(A):.1f}")
print(f"inv(A):\n{np.linalg.inv(A)}")

# Eigenvalues — used in PCA
eigenvalues, eigenvectors = np.linalg.eig(A)
print(f"\nEigenvalues: {eigenvalues.round(3)}")
print(f"Eigenvectors:\n{eigenvectors.round(3)}")

# Norms — used for regularization, similarity
v = np.array([3.0, 4.0])
print(f"\nL2 norm (Euclidean): {np.linalg.norm(v)}")       # = 5.0
print(f"L1 norm (Manhattan): {np.linalg.norm(v, ord=1)}")  # = 7.0

# Cosine similarity (used in NLP/embeddings)
def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

u = np.array([1.0, 0.0, 0.0])
v1 = np.array([1.0, 0.0, 0.0])   # same direction
v2 = np.array([0.0, 1.0, 0.0])   # orthogonal

print(f"\nCosine sim (same direction):    {cosine_similarity(u, v1):.1f}")   # 1.0
print(f"Cosine sim (perpendicular):     {cosine_similarity(u, v2):.1f}")    # 0.0


# ── 6. Practical: implement moving average ────────────────────
print("\n" + "=" * 60)
print("6. PRACTICAL — moving average (no loop)")
print("=" * 60)

def moving_average(arr: np.ndarray, window: int) -> np.ndarray:
    """
    Compute moving average using cumsum trick — no loop needed.
    Much faster than convolve for large windows.
    """
    cumsum = np.cumsum(np.insert(arr, 0, 0))    # prepend 0
    return (cumsum[window:] - cumsum[:-window]) / window

prices = np.array([10, 12, 11, 14, 13, 16, 15, 18, 17, 20], dtype=float)
ma3 = moving_average(prices, window=3)

print(f"Prices:   {prices}")
print(f"MA(3):    {ma3.round(2)}")

# Verify first value manually: (10+12+11)/3 = 11.0
assert abs(ma3[0] - (10+12+11)/3) < 1e-10

print("\nLesson 2 complete — run lesson 3 for Pandas basics!")
