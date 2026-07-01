"""
Phase 7 — Lesson 4: Pandas Operations

Topics: groupby, merge/join, pivot tables, missing data, apply,
        string methods, datetime, and memory optimization.
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

pd.set_option("display.max_columns", 15)
pd.set_option("display.width", 100)

# ── Setup — sales dataset ─────────────────────────────────────
rng = np.random.default_rng(seed=42)

n = 200
cities     = rng.choice(["NYC", "LA", "Chicago", "Houston"], size=n)
products   = rng.choice(["Laptop", "Phone", "Tablet", "Watch"], size=n)
categories = {"Laptop": "Electronics", "Phone": "Electronics",
              "Tablet": "Electronics", "Watch": "Accessories"}
quantities = rng.integers(1, 10, size=n)
prices     = {"Laptop": 1200, "Phone": 800, "Tablet": 500, "Watch": 250}

sales = pd.DataFrame({
    "date":     pd.date_range("2026-01-01", periods=n, freq="D"),
    "city":     cities,
    "product":  products,
    "category": [categories[p] for p in products],
    "quantity": quantities,
    "price":    [prices[p] + rng.integers(-50, 50) for p in products],
})
sales["revenue"] = sales["quantity"] * sales["price"]

print("Sales dataset:")
print(sales.head(8))
print(f"\nShape: {sales.shape}")


# ── 1. GroupBy ────────────────────────────────────────────────
print("\n" + "=" * 60)
print("1. GROUPBY — like SQL GROUP BY")
print("=" * 60)

groupby_note = """
JS comparison:
  df.groupby("city")["revenue"].sum()
  ≈ SQL: SELECT city, SUM(revenue) FROM sales GROUP BY city
  ≈ JS:  sales.reduce((acc, row) => { acc[row.city] = (acc[row.city]||0) + row.revenue; return acc }, {})
"""
print(groupby_note)

# Simple aggregation
by_city = sales.groupby("city")["revenue"].sum().sort_values(ascending=False)
print("Revenue by city:")
print(by_city)

# Multiple aggregations at once
by_product = (
    sales.groupby("product")
    .agg(
        total_revenue=("revenue",  "sum"),
        avg_price    =("price",    "mean"),
        total_qty    =("quantity", "sum"),
        n_sales      =("revenue",  "count"),
    )
    .round(2)
    .sort_values("total_revenue", ascending=False)
)
print("\nBy product:")
print(by_product)

# Group by multiple columns
by_city_product = (
    sales.groupby(["city", "product"])["revenue"]
    .sum()
    .reset_index()           # convert multi-index back to columns
    .sort_values("revenue", ascending=False)
    .head(6)
)
print("\nTop city+product combinations:")
print(by_city_product)

# transform() — compute group stats but keep original rows
# Unlike agg(), transform() returns same length as original DataFrame
sales["city_avg_revenue"] = (
    sales.groupby("city")["revenue"].transform("mean").round(2)
)
sales["vs_city_avg"] = sales["revenue"] - sales["city_avg_revenue"]
print(f"\nWith city average (transform):\n{sales[['city','revenue','city_avg_revenue','vs_city_avg']].head(5)}")


# ── 2. Merge / Join ───────────────────────────────────────────
print("\n" + "=" * 60)
print("2. MERGE — like SQL JOIN")
print("=" * 60)

# Create a second table — product details
products_df = pd.DataFrame({
    "product":      ["Laptop", "Phone", "Tablet", "Watch"],
    "supplier":     ["Dell", "Apple", "Samsung", "Garmin"],
    "warranty_yrs": [2, 1, 1, 2],
    "cost":         [800, 600, 350, 150],
})

# INNER JOIN — only matching rows (default how="inner")
merged = pd.merge(sales, products_df, on="product")
print(f"Inner join shape: {merged.shape}")
print(merged[["product", "price", "cost", "supplier", "warranty_yrs"]].head(4))

# LEFT JOIN — keep all rows from left (sales), NaN where no match
products_extended = pd.concat([
    products_df,
    pd.DataFrame([{"product": "Headphones", "supplier": "Sony",
                   "warranty_yrs": 1, "cost": 100}])
])
merged_left = pd.merge(sales, products_extended, on="product", how="left")
print(f"\nLeft join supplier NaN count: {merged_left['supplier'].isna().sum()}")

# merge on different column names
orders    = pd.DataFrame({"order_id": [1,2,3], "uid": [10, 20, 30]})
users_ref = pd.DataFrame({"user_id":  [10, 20, 30], "name": ["A","B","C"]})
result = pd.merge(orders, users_ref, left_on="uid", right_on="user_id")
print(f"\nDifferent key names:\n{result}")


# ── 3. Pivot tables ───────────────────────────────────────────
print("\n" + "=" * 60)
print("3. PIVOT TABLES")
print("=" * 60)

pivot = pd.pivot_table(
    sales,
    values="revenue",
    index="city",
    columns="product",
    aggfunc="sum",
    fill_value=0,
)
print("Revenue pivot (city × product):")
print(pivot)

# unstack() — convert multi-index to pivot
pivot2 = (
    sales.groupby(["city", "product"])["revenue"]
    .sum()
    .unstack(fill_value=0)
)
print(f"\nunstack() gives same result: {pivot.equals(pivot2)}")


# ── 4. Missing data ───────────────────────────────────────────
print("\n" + "=" * 60)
print("4. MISSING DATA (NaN)")
print("=" * 60)

# Create data with missing values
dirty = pd.DataFrame({
    "name":   ["Alice", "Bob", None, "Dave", "Eve"],
    "age":    [30, None, 35, 28, None],
    "salary": [95000, 72000, None, 85000, 98000],
    "city":   ["NYC", "LA", "NYC", None, "LA"],
})
print("Dirty data:")
print(dirty)

print(f"\nMissing values per column:\n{dirty.isna().sum()}")
print(f"Total missing: {dirty.isna().sum().sum()}")

# Drop rows with ANY missing value
print(f"\nAfter dropna(): {len(dirty.dropna())} rows left")

# Drop rows missing in specific columns
print(f"dropna(subset=['age']): {len(dirty.dropna(subset=['age']))} rows left")

# Fill missing values
filled = dirty.copy()
filled["age"]    = dirty["age"].fillna(dirty["age"].median())
filled["salary"] = dirty["salary"].fillna(dirty["salary"].mean())
filled["city"]   = dirty["city"].fillna("Unknown")
filled["name"]   = dirty["name"].fillna("Anonymous")
print(f"\nAfter fillna:\n{filled}")

# Forward fill / backward fill (useful for time series)
ts = pd.DataFrame({
    "date":  pd.date_range("2026-01-01", periods=5),
    "price": [100, None, None, 103, None],
})
ts["ffill"] = ts["price"].ffill()    # carry forward last known value
ts["bfill"] = ts["price"].bfill()    # fill with next known value
print(f"\nTime series fill:\n{ts}")


# ── 5. Apply — row/column functions ──────────────────────────
print("\n" + "=" * 60)
print("5. APPLY — custom functions")
print("=" * 60)

apply_note = """
.apply(func) runs a function on each row (axis=1) or column (axis=0).
Like JS's array.map() but for DataFrames.

Use sparingly — apply() is slower than vectorized operations.
Prefer: df["col"] * 2  over  df["col"].apply(lambda x: x * 2)
"""
print(apply_note)

df = sales[["product", "quantity", "price", "revenue"]].head(8).copy()

# Apply on a Series (column)
df["price_tier"] = df["price"].apply(
    lambda p: "premium" if p > 700 else ("mid" if p > 400 else "budget")
)

# Apply on each row (axis=1)
def classify_order(row):
    total = row["quantity"] * row["price"]
    if total > 5000:
        return "large"
    elif total > 1000:
        return "medium"
    return "small"

df["order_size"] = df.apply(classify_order, axis=1)
print(df)

# Faster alternative with np.select (vectorized)
conditions = [
    df["revenue"] > 5000,
    df["revenue"] > 1000,
]
choices = ["large", "medium"]
df["order_size_fast"] = np.select(conditions, choices, default="small")
print(f"\nnp.select result matches apply: {(df['order_size'] == df['order_size_fast']).all()}")


# ── 6. String operations ──────────────────────────────────────
print("\n" + "=" * 60)
print("6. STRING OPERATIONS (.str accessor)")
print("=" * 60)

emails = pd.Series([
    "Alice.Smith@Example.COM",
    "bob.jones@gmail.com",
    "  carol@outlook.com  ",
    "DAVE@YAHOO.COM",
])

clean = (
    emails
    .str.strip()
    .str.lower()
)
print(f"Cleaned emails:\n{clean.values}")

domains = clean.str.split("@").str[1]
print(f"\nDomains:\n{domains.values}")

print(f"\nContains 'gmail': {clean.str.contains('gmail').values}")
print(f"Starts with 'alice': {clean.str.startswith('alice').values}")


# ── 7. Datetime operations ────────────────────────────────────
print("\n" + "=" * 60)
print("7. DATETIME — .dt accessor")
print("=" * 60)

ts_df = sales[["date", "revenue"]].copy()
ts_df["month"]    = ts_df["date"].dt.month
ts_df["day_name"] = ts_df["date"].dt.day_name()
ts_df["week"]     = ts_df["date"].dt.isocalendar().week

# Monthly aggregation — like SQL's DATE_TRUNC
monthly = (
    sales.resample("ME", on="date")["revenue"]
    .sum()
    .reset_index()
    .rename(columns={"date": "month_end", "revenue": "monthly_revenue"})
)
print("Monthly revenue:")
print(monthly)

# 7-day rolling average
daily = sales.resample("D", on="date")["revenue"].sum()
rolling_avg = daily.rolling(window=7).mean()
print(f"\n7-day rolling avg (last 5):\n{rolling_avg.tail()}")


print("\nLesson 4 complete — run lesson 5 for visualization!")
