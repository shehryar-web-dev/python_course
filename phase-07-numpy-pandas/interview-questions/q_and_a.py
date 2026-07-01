"""
Phase 7 — NumPy & Pandas Interview Questions & Answers
Run: python q_and_a.py

Q1. What's the difference between loc and iloc in Pandas?
Q2. What is vectorization and why is NumPy faster than a Python loop?
Q3. How would you handle a DataFrame with 100M rows that doesn't fit in memory?
Q4. What is broadcasting in NumPy?
Q5. What is the difference between groupby().agg() and groupby().transform()?
Q6. How do you avoid the N+1 equivalent in Pandas (chained indexing / SettingWithCopyWarning)?
Q7. What's the difference between merge(), join(), and concat()?
Q8. When would you use Parquet over CSV?
"""
import numpy as np
import pandas as pd

print("=" * 60)
print("Q1: loc vs iloc")
print("=" * 60)

Q1 = """
loc  → label-based indexing  (row labels, column names)
iloc → position-based indexing (integer positions 0, 1, 2, ...)

The confusion: when the index IS integers, loc and iloc behave
differently at the boundaries.
"""
print(Q1)

df = pd.DataFrame({
    "name":   ["Alice", "Bob", "Carol", "Dave"],
    "salary": [95000,   72000, 110000,  85000],
}, index=[10, 20, 30, 40])   # non-default integer index

print(df)
print(f"\ndf.loc[10]    → row with LABEL 10:\n{df.loc[10]}")
print(f"\ndf.iloc[0]    → row at POSITION 0:\n{df.iloc[0]}")
# Both return Alice, but for different reasons

print(f"\ndf.loc[10:30] → labels 10 to 30 (INCLUSIVE!):\n{df.loc[10:30]}")
print(f"\ndf.iloc[0:2]  → positions 0 to 2 (EXCLUSIVE, like Python slice):\n{df.iloc[0:2]}")

# Column selection
print(f"\ndf.loc[:, 'salary'] = {df.loc[:, 'salary'].values}")
print(f"df.iloc[:, 1]       = {df.iloc[:, 1].values}")

# Rule of thumb:
print("""
Rule of thumb:
  Use loc  when working with meaningful labels (dates, names, IDs)
  Use iloc when working with positional slicing (first N rows, etc.)
  loc slice end is INCLUSIVE; iloc slice end is EXCLUSIVE
""")

assert df.loc[10, "name"] == "Alice"
assert df.iloc[0, 0] == "Alice"
print("  loc vs iloc assertions ✓\n")


# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q2: Vectorization — why NumPy is fast")
print("=" * 60)

Q2 = """
Vectorization: applying an operation to an entire array at once,
without a Python-level loop.

Why it's faster:
  1. NumPy operations are implemented in C (compiled, not interpreted)
  2. SIMD: CPU processes multiple numbers in one instruction (SSE/AVX)
  3. No Python overhead per element: function call, GC, object creation
  4. Memory contiguous: C arrays are cache-friendly (spatial locality)

Python loop:
  result = [x ** 2 for x in range(1_000_000)]   # 1 billion Python ops

NumPy vectorized:
  result = np.arange(1_000_000) ** 2             # one C call
"""
print(Q2)

import time
N = 1_000_000

t0 = time.perf_counter()
py = [x ** 2 for x in range(N)]
py_ms = (time.perf_counter() - t0) * 1000

arr = np.arange(N)
t0 = time.perf_counter()
np_result = arr ** 2
np_ms = (time.perf_counter() - t0) * 1000

print(f"  Python loop:      {py_ms:.1f} ms")
print(f"  NumPy vectorized: {np_ms:.1f} ms")
print(f"  Speedup:          ~{py_ms/max(np_ms, 0.01):.0f}×\n")


# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q3: 100M-row DataFrame — out-of-core strategies")
print("=" * 60)

Q3 = """
Strategy 1: Read in chunks
  for chunk in pd.read_csv("huge.csv", chunksize=100_000):
      process(chunk)          # each chunk fits in memory
      # aggregate partial results, then combine

Strategy 2: Use Parquet + column selection
  pd.read_parquet("data.parquet", columns=["col1", "col2"])
  → reads only the needed columns (columnar format)
  → 10–100× less memory than reading all columns from CSV

Strategy 3: Filter while reading
  pd.read_csv("huge.csv", usecols=["id","amount"], dtype={"id": np.int32})

Strategy 4: Use Polars (modern Pandas alternative)
  import polars as pl
  df = pl.scan_csv("huge.csv").filter(pl.col("city") == "NYC").collect()
  → lazy evaluation: plans the query, reads only needed rows

Strategy 5: Use Dask (parallel Pandas)
  import dask.dataframe as dd
  ddf = dd.read_csv("huge*.csv")   # reads multiple CSVs lazily
  result = ddf.groupby("city")["revenue"].sum().compute()

Strategy 6: Push to a database
  If data doesn't fit in RAM at all → PostgreSQL + SQLAlchemy
  Let the database handle aggregations, Pandas only fetches the result

Memory tips:
  - Use int32 instead of int64 (saves 50%)
  - Use float32 instead of float64 (saves 50%)
  - Use pd.Categorical for string columns with few unique values
    df["city"] = df["city"].astype("category")  → 90% memory reduction
"""
print(Q3)

# Demo: category dtype
cities = pd.Series(["NYC", "LA", "Chicago"] * 100_000)
cat_cities = cities.astype("category")
print(f"  Regular string:   {cities.nbytes:,} bytes")
print(f"  Category dtype:   {cat_cities.nbytes:,} bytes  ({cat_cities.nbytes/cities.nbytes*100:.0f}%)\n")


# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q4: Broadcasting")
print("=" * 60)

Q4 = """
Broadcasting: NumPy "stretches" smaller arrays to match the shape
of larger arrays when doing element-wise operations.

Rules (applied right-to-left):
  1. If ndim differs, prepend 1s to the smaller shape
  2. Dimensions of size 1 are stretched to match the other
  3. Dimensions that differ AND neither is 1 → ValueError

Shape examples:
  (3, 3) op (3,)    → (3,) becomes (1,3) → (3,3)  ✓
  (3, 1) op (1, 4)  → (3,4)                        ✓
  (3, 3) op (2,)    → ERROR (3 vs 2, neither is 1)
"""
print(Q4)

matrix = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
row    = np.array([10, 20, 30])   # shape (3,)
col    = np.array([[10], [20], [30]])  # shape (3,1)

print(f"matrix + row (adds same row to each row):\n{matrix + row}")
print(f"\nmatrix + col (adds different amount to each row):\n{matrix + col}")

# Most common ML use case: standardize features
X = np.array([[1, 200, 0.5], [2, 150, 0.8], [3, 180, 0.6]])
mean = X.mean(axis=0)   # shape (3,) — one mean per feature
std  = X.std(axis=0)    # shape (3,)
X_std = (X - mean) / std    # both broadcast: (3,3) - (3,) = (3,3)
print(f"\nStandardized X:\n{X_std.round(3)}")
print(f"Means: {X_std.mean(axis=0).round(10)}  (should be ~0)\n")


# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q5: groupby().agg() vs groupby().transform()")
print("=" * 60)

Q5 = """
.agg() → reduces: returns ONE row per group (like SQL GROUP BY)
.transform() → preserves: returns SAME shape as input (one value per original row)

Use agg() when: summarizing (total revenue by city)
Use transform() when: adding group-level info to each row (city avg, rank within group)
"""
print(Q5)

sales = pd.DataFrame({
    "city":    ["NYC", "NYC", "LA", "LA", "NYC"],
    "revenue": [1000,   2000,  500,  800,  1500],
})

agg_result = sales.groupby("city")["revenue"].sum()
transform_result = sales.groupby("city")["revenue"].transform("sum")

print(f"agg() result (2 rows):\n{agg_result}\n")
print(f"transform() result (5 rows, same as input):\n{transform_result.values}")

# Typical use: add city_total as a column alongside original rows
sales["city_total"] = transform_result
sales["pct_of_city"] = (sales["revenue"] / sales["city_total"] * 100).round(1)
print(f"\nWith transform columns:\n{sales}\n")


# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q6: SettingWithCopyWarning / chained indexing")
print("=" * 60)

Q6 = """
Problem: chained indexing creates an ambiguous copy-or-view.
  df[df["city"] == "NYC"]["salary"] = 999   # WRONG — may silently fail
  # Is df[df["city"]=="NYC"] a copy or a view? Pandas doesn't guarantee.

Fix: always use .loc[] for assignment:
  df.loc[df["city"] == "NYC", "salary"] = 999   # CORRECT

Another fix: use .copy() when slicing for a new DataFrame:
  nyc = df[df["city"] == "NYC"].copy()   # explicitly a copy
  nyc["salary"] = 999                    # safe — modifies only nyc

Modern Pandas (2.0+) uses Copy-on-Write (CoW) which makes this
less dangerous — but still good habit to use .loc[] for assignments.
"""
print(Q6)

df2 = pd.DataFrame({"city": ["NYC", "LA", "NYC"], "salary": [1000, 2000, 3000]})
df2.loc[df2["city"] == "NYC", "salary"] = 99999
print(f"  After .loc assignment:\n{df2}\n")


# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q7: merge() vs join() vs concat()")
print("=" * 60)

Q7 = """
pd.merge(left, right, on="key")
  → Most flexible. Like SQL JOIN.
  → Can join on any column(s), handles left/right/inner/outer.

df.join(other, on="key")
  → Shortcut for merging on the INDEX of the right DataFrame.
  → Less flexible but convenient when index = key.

pd.concat([df1, df2])
  → Stacks DataFrames vertically (axis=0) or horizontally (axis=1).
  → No key/join logic — just stacks.
  → Like SQL UNION ALL (axis=0) or adding new columns (axis=1).

Rule of thumb:
  JOIN on columns → pd.merge()
  JOIN on index   → df.join()
  STACK rows      → pd.concat([a, b], axis=0)
  STACK columns   → pd.concat([a, b], axis=1)
"""
print(Q7)


# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q8: Parquet vs CSV")
print("=" * 60)

Q8 = """
CSV (text format):
  ✅ Human-readable, universal
  ✅ Works anywhere (Excel, any language)
  ❌ No schema (all columns read as strings, must infer types)
  ❌ No compression by default (large files)
  ❌ Must read entire file to process any part
  ❌ Slow for large files

Parquet (binary columnar format):
  ✅ Stores column types (int, float, datetime, category)
  ✅ Columnar: reads only the columns you need (huge speedup)
  ✅ Built-in compression (Snappy/Zstd) — typically 5-10× smaller than CSV
  ✅ Schema preserved — no dtype inference needed
  ✅ 10-100× faster reads for analytics queries
  ❌ Not human-readable
  ❌ Needs a library to read (pandas, pyarrow, duckdb, etc.)

When to use each:
  CSV:     sharing with non-technical users, config files, tiny datasets
  Parquet: data pipelines, analytics, anything > 100K rows, ML datasets

  df.to_parquet("data.parquet")
  df = pd.read_parquet("data.parquet", columns=["id", "amount"])
  → reads ONLY 2 columns, skipping all others
"""
print(Q8)

print("─" * 60)
print("All 8 Q&As complete! Key takeaways:")
print("  1. loc=labels (inclusive slice), iloc=positions (exclusive)")
print("  2. Vectorization: C-level, SIMD, no Python overhead per element")
print("  3. 100M rows: chunks, Parquet columns, Polars, Dask, or push to DB")
print("  4. Broadcasting stretches dims of size 1 to match the other array")
print("  5. agg()=reduce to groups; transform()=keep original shape")
print("  6. Always use .loc[] for conditional assignment")
print("  7. merge=JOIN on column; join=JOIN on index; concat=STACK")
print("  8. Parquet for pipelines; CSV for sharing with humans")
