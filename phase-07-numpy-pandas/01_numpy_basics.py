"""
Phase 7 — Lesson 1: NumPy Basics

NumPy is the foundation of ALL numerical computing in Python.
PyTorch tensors, TensorFlow tensors, Pandas DataFrames — they all
use NumPy arrays under the hood or follow its exact same API.

Install: uv add numpy

JS comparison: there is NO direct JS equivalent for NumPy.
The closest is typed arrays (Float32Array) but NumPy is vastly more powerful.
Math libraries like ml-matrix exist but are rarely used in JS.
"""
import numpy as np

print(f"NumPy version: {np.__version__}")

# ── 1. Creating arrays ────────────────────────────────────────
print("\n" + "=" * 60)
print("1. CREATING ARRAYS")
print("=" * 60)

# From Python list
a = np.array([1, 2, 3, 4, 5])
print(f"From list:     {a}  dtype={a.dtype}  shape={a.shape}")

# 2D array (matrix)
matrix = np.array([[1, 2, 3],
                   [4, 5, 6],
                   [7, 8, 9]])
print(f"2D array shape: {matrix.shape}  (rows × cols)")

# Built-in constructors
print(f"\nnp.zeros(5):      {np.zeros(5)}")
print(f"np.ones((2,3)):\n{np.ones((2,3))}")
print(f"np.eye(3):\n{np.eye(3)}")           # identity matrix
print(f"np.arange(0,10,2): {np.arange(0, 10, 2)}")    # like range()
print(f"np.linspace(0,1,5): {np.linspace(0, 1, 5)}")  # evenly spaced

# Specify dtype
floats = np.array([1, 2, 3], dtype=np.float32)
print(f"\nExplicit float32: {floats}  dtype={floats.dtype}")

# Random arrays (important for ML)
rng = np.random.default_rng(seed=42)   # reproducible
rand = rng.random((3, 3))             # uniform [0, 1)
print(f"\nRandom 3×3:\n{rand.round(3)}")

normal = rng.normal(loc=0, scale=1, size=(2, 4))   # Gaussian
print(f"\nGaussian 2×4:\n{normal.round(3)}")


# ── 2. Array attributes ───────────────────────────────────────
print("\n" + "=" * 60)
print("2. ARRAY ATTRIBUTES")
print("=" * 60)

a = np.array([[1.0, 2.0, 3.0],
              [4.0, 5.0, 6.0]])

print(f"shape:   {a.shape}")    # (rows, cols) — like tensor dimensions
print(f"ndim:    {a.ndim}")     # number of dimensions
print(f"dtype:   {a.dtype}")    # element type
print(f"size:    {a.size}")     # total elements = rows × cols
print(f"nbytes:  {a.nbytes}")   # memory usage in bytes

# JS analogy: a.shape is like [rows, cols] in ml-matrix
# dtype is critical for ML — float32 uses half the memory of float64
# PyTorch tensors have the SAME attributes: .shape, .dtype, .ndim


# ── 3. Indexing and slicing ───────────────────────────────────
print("\n" + "=" * 60)
print("3. INDEXING AND SLICING")
print("=" * 60)

a = np.array([10, 20, 30, 40, 50])

print(f"a[0]   = {a[0]}")          # first element
print(f"a[-1]  = {a[-1]}")         # last element
print(f"a[1:4] = {a[1:4]}")        # slice [start:stop) — same as JS
print(f"a[::2] = {a[::2]}")        # every 2nd element
print(f"a[::-1]= {a[::-1]}")       # reversed

# 2D indexing
m = np.array([[1, 2, 3],
              [4, 5, 6],
              [7, 8, 9]])

print(f"\nm[1, 2]   = {m[1, 2]}")   # row 1, col 2 = 6
print(f"m[0, :]   = {m[0, :]}")    # first row
print(f"m[:, 1]   = {m[:, 1]}")    # second column
print(f"m[1:, 1:] =\n{m[1:, 1:]}")  # bottom-right 2×2 submatrix

# Boolean indexing — JavaScript has no direct equivalent
a = np.array([1, -2, 3, -4, 5])
mask = a > 0
print(f"\nBoolean mask: {mask}")
print(f"a[a > 0]:     {a[mask]}")   # filter positive values
print(f"a[a < 0] = 0: ", end="")
b = a.copy()
b[b < 0] = 0
print(b)


# ── 4. Array operations — VECTORIZED ─────────────────────────
print("\n" + "=" * 60)
print("4. VECTORIZED OPERATIONS — the key difference from JS")
print("=" * 60)

ops_explanation = """
In JavaScript, to add 2 to every element of an array:
  const arr = [1, 2, 3, 4, 5];
  const result = arr.map(x => x + 2);    // [3, 4, 5, 6, 7]

In NumPy, NO loop needed — the operation is vectorized:
  a = np.array([1, 2, 3, 4, 5])
  result = a + 2                          # [3, 4, 5, 6, 7]

Why it's faster:
  - NumPy operations are implemented in C
  - Operations run on entire arrays at once (SIMD instructions)
  - For large arrays: 10-100× faster than Python loops
"""
print(ops_explanation)

a = np.array([1, 2, 3, 4, 5])

print(f"a + 2    = {a + 2}")
print(f"a * 3    = {a * 3}")
print(f"a ** 2   = {a ** 2}")
print(f"a / 2.0  = {a / 2.0}")
print(f"np.sqrt(a) = {np.sqrt(a).round(3)}")
print(f"np.exp(a)  = {np.exp(a).round(2)}")
print(f"np.log(a)  = {np.log(a).round(3)}")

# Element-wise operations between arrays
b = np.array([10, 20, 30, 40, 50])
print(f"\na + b  = {a + b}")
print(f"a * b  = {a * b}")

# Aggregate functions
print(f"\nsum:    {a.sum()}")
print(f"mean:   {a.mean()}")
print(f"std:    {a.std():.4f}")
print(f"min:    {a.min()}  max: {a.max()}")
print(f"cumsum: {a.cumsum()}")      # running total

# 2D aggregation along axes
m = np.array([[1, 2, 3],
              [4, 5, 6]])
print(f"\nm.sum(axis=0) = {m.sum(axis=0)}")   # sum each column
print(f"m.sum(axis=1) = {m.sum(axis=1)}")   # sum each row
print(f"m.mean()      = {m.mean()}")         # grand mean


# ── 5. Performance comparison ─────────────────────────────────
print("\n" + "=" * 60)
print("5. SPEED — NumPy vs Python loop")
print("=" * 60)

import time

N = 1_000_000

# Python loop
data = list(range(N))
t0 = time.perf_counter()
result_py = [x * 2 for x in data]
py_time = (time.perf_counter() - t0) * 1000

# NumPy vectorized
arr = np.arange(N)
t0 = time.perf_counter()
result_np = arr * 2
np_time = (time.perf_counter() - t0) * 1000

print(f"Python list comprehension: {py_time:.1f} ms")
print(f"NumPy vectorized:          {np_time:.1f} ms")
print(f"Speedup: ~{py_time / max(np_time, 0.01):.0f}×")


# ── 6. dtype matters for ML ───────────────────────────────────
print("\n" + "=" * 60)
print("6. DTYPE — why it matters for AI/ML")
print("=" * 60)

dtype_info = """
ML models operate in float32 by default (not float64).
Using float64 doubles memory and slows down GPU operations.

PyTorch default:  float32 (torch.float32)
NumPy default:    float64 (np.float64)  ← can cause issues!

Always convert to float32 before feeding to PyTorch:
  tensor = torch.from_numpy(array.astype(np.float32))
  # or
  tensor = torch.tensor(array, dtype=torch.float32)
"""
print(dtype_info)

a64 = np.array([1.0, 2.0, 3.0])          # float64 (8 bytes/element)
a32 = a64.astype(np.float32)             # float32 (4 bytes/element)
int8 = np.array([0, 1], dtype=np.int8)   # 1 byte/element (for labels)

print(f"float64: {a64.dtype}  size={a64.nbytes} bytes")
print(f"float32: {a32.dtype}  size={a32.nbytes} bytes  (half the memory!)")
print(f"int8:    {int8.dtype}  size={int8.nbytes} bytes")

print("\nLesson 1 complete — run lesson 2 for advanced NumPy!")
