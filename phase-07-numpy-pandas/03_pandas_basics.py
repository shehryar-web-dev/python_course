"""
Phase 7 — Lesson 3: Pandas Basics

Pandas is the #1 data manipulation library in Python.
Think of it as a programmable Excel/Google Sheets with Python syntax.

Install: uv add pandas

JS comparison:
  Pandas DataFrame ≈ an in-memory SQL table / JSON array of objects
  There's no direct JS equivalent — Danfo.js exists but is rarely used.
"""
import numpy as np
import pandas as pd

pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 100)
print(f"Pandas version: {pd.__version__}")


# ── 1. Series — 1D labeled array ─────────────────────────────
print("\n" + "=" * 60)
print("1. SERIES — labeled 1D array")
print("=" * 60)

# Series = NumPy array + an index (labels)
# Like a Python dict but supports vectorized operations

s = pd.Series([10, 20, 30, 40, 50])
print(f"Default index:\n{s}\n")

# Custom index (labels)
s = pd.Series(
    [100, 85, 92, 78],
    index=["Alice", "Bob", "Carol", "Dave"],
    name="Score"
)
print(f"Named index:\n{s}\n")

# Access by label (like dict) or position
print(f"s['Alice'] = {s['Alice']}")     # label access — like dict key
print(f"s.iloc[0]  = {s.iloc[0]}")     # positional access

# Vectorized ops work the same as NumPy
print(f"\nScores above 85: {s[s > 85].values}")
print(f"Mean score:      {s.mean():.1f}")
print(f"Rank:            \n{s.rank(ascending=False).astype(int)}")

# From dict
s_from_dict = pd.Series({"x": 1, "y": 2, "z": 3})
print(f"\nFrom dict:\n{s_from_dict}")


# ── 2. DataFrame — 2D labeled table ──────────────────────────
print("\n" + "=" * 60)
print("2. DATAFRAME — 2D labeled table")
print("=" * 60)

# From a list of dicts (most common in practice — like JSON array)
data = [
    {"name": "Alice",   "age": 30, "city": "NYC",  "salary": 95000},
    {"name": "Bob",     "age": 25, "city": "LA",   "salary": 72000},
    {"name": "Carol",   "age": 35, "city": "NYC",  "salary": 110000},
    {"name": "Dave",    "age": 28, "city": "NYC",  "salary": 85000},
    {"name": "Eve",     "age": 32, "city": "LA",   "salary": 98000},
    {"name": "Frank",   "age": 45, "city": "Chicago", "salary": 125000},
]

df = pd.DataFrame(data)
print(df)
print(f"\nShape: {df.shape}  (rows × cols)")
print(f"Columns: {list(df.columns)}")
print(f"dtypes:\n{df.dtypes}")


# ── 3. Reading / writing files ────────────────────────────────
print("\n" + "=" * 60)
print("3. FILE I/O")
print("=" * 60)

io_examples = """
Reading:
  df = pd.read_csv("data.csv")                       # most common
  df = pd.read_csv("data.csv", index_col="id")       # use a column as index
  df = pd.read_csv("data.csv", nrows=1000)           # read first 1000 rows
  df = pd.read_csv("data.csv", parse_dates=["date"]) # auto-parse dates
  df = pd.read_json("data.json")
  df = pd.read_excel("data.xlsx", sheet_name="Sheet1")
  df = pd.read_parquet("data.parquet")               # fast columnar format
  df = pd.read_sql("SELECT * FROM users", con=engine) # from SQLAlchemy engine

Writing:
  df.to_csv("output.csv", index=False)   # index=False = don't write row numbers
  df.to_json("output.json", orient="records")
  df.to_parquet("output.parquet")        # recommended for large datasets
  df.to_excel("output.xlsx")

JS comparison:
  pd.read_csv()  ≈  fs.readFileSync() + csv-parse
  df.to_csv()    ≈  JSON.stringify() + fs.writeFileSync()
"""
print(io_examples)


# ── 4. Exploration methods ────────────────────────────────────
print("\n" + "=" * 60)
print("4. EXPLORING A DATAFRAME")
print("=" * 60)

print("--- df.head(3) ---")
print(df.head(3))

print("\n--- df.tail(2) ---")
print(df.tail(2))

print("\n--- df.info() ---")
df.info()

print("\n--- df.describe() ---")
print(df.describe())

print("\n--- df.value_counts() ---")
print(df["city"].value_counts())

print("\n--- df.nunique() ---")
print(df.nunique())    # number of unique values per column


# ── 5. Column access and selection ───────────────────────────
print("\n" + "=" * 60)
print("5. SELECTING COLUMNS AND ROWS")
print("=" * 60)

# Single column → Series
ages = df["age"]
print(f"Single column:\n{ages.values}")

# Multiple columns → DataFrame
subset = df[["name", "salary"]]
print(f"\nMultiple columns:\n{subset}")

# loc  → label-based: df.loc[row_label, col_label]
# iloc → position-based: df.iloc[row_int, col_int]

print(f"\ndf.loc[0, 'name'] = {df.loc[0, 'name']}")
print(f"df.iloc[0, 0]     = {df.iloc[0, 0]}")
print(f"\nFirst 2 rows, name+salary:\n{df.loc[0:1, ['name', 'salary']]}")
print(f"\nFirst 2 rows, first 2 cols:\n{df.iloc[:2, :2]}")


# ── 6. Filtering rows ─────────────────────────────────────────
print("\n" + "=" * 60)
print("6. FILTERING ROWS — boolean masking")
print("=" * 60)

# Single condition
print("Salary > 90000:")
print(df[df["salary"] > 90000])

# Multiple conditions — use & (AND), | (OR), ~ (NOT)
# NOT Python's `and`/`or` — those don't work with Series
print("\nNYC AND salary > 90000:")
print(df[(df["city"] == "NYC") & (df["salary"] > 90000)])

# .isin() — like SQL's IN clause
print("\nCity in [NYC, LA]:")
print(df[df["city"].isin(["NYC", "LA"])])

# .between()
print("\nAge between 28 and 35:")
print(df[df["age"].between(28, 35)])

# .query() — string-based (cleaner for complex filters)
print("\ndf.query('city == \"NYC\" and salary > 85000'):")
print(df.query('city == "NYC" and salary > 85000'))


# ── 7. Adding and modifying columns ──────────────────────────
print("\n" + "=" * 60)
print("7. ADDING / MODIFYING COLUMNS")
print("=" * 60)

df["salary_k"]     = df["salary"] / 1000          # new computed column
df["senior"]       = df["age"] >= 35              # boolean column
df["name_upper"]   = df["name"].str.upper()       # string operation

print(df[["name", "salary", "salary_k", "senior", "name_upper"]])

# .assign() — chained, returns new DataFrame (doesn't mutate)
df2 = (
    df
    .assign(tax_rate=lambda d: np.where(d["salary"] > 100000, 0.35, 0.25))
    .assign(net_salary=lambda d: d["salary"] * (1 - d["tax_rate"]))
)
print(f"\nWith tax:\n{df2[['name', 'salary', 'tax_rate', 'net_salary']]}")

print("\nLesson 3 complete — run lesson 4 for Pandas operations!")
