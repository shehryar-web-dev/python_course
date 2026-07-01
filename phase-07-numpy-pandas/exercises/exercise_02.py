"""
Exercise 02 — Join Two DataFrames, Handle Missing Values, Derive Column

Goal:
  1. Merge two DataFrames on a key (left join)
  2. Handle NaN values in multiple ways
  3. Compute a derived column from the merged result
  4. Summarize with groupby

Run: python exercise_02.py
"""
import numpy as np
import pandas as pd

# ── Dataset 1: Orders ─────────────────────────────────────────
orders = pd.DataFrame({
    "order_id":   [1001, 1002, 1003, 1004, 1005, 1006, 1007],
    "customer_id":[  10,   20,   10,   30,   20,   40,   10],
    "product":    ["Laptop", "Phone", "Phone", "Laptop", "Tablet", "Laptop", "Watch"],
    "quantity":   [     1,      2,      1,      3,      1,      2,      1],
    "discount":   [  0.10,    None,   0.05,   None,   0.20,   None,   0.15],
})

# ── Dataset 2: Customers ──────────────────────────────────────
customers = pd.DataFrame({
    "customer_id": [10, 20, 30],                            # note: 40 is missing!
    "name":        ["Alice", "Bob", "Carol"],
    "tier":        ["gold", "silver", "gold"],
    "credit_limit":[10000,   5000,    8000],
})

# ── Dataset 3: Product prices ─────────────────────────────────
product_prices = pd.DataFrame({
    "product": ["Laptop", "Phone", "Tablet", "Watch"],
    "price":   [ 1200,     800,     500,      250],
})


print("=" * 55)
print("Step 1: LEFT JOIN orders → customers")
print("=" * 55)

merged = pd.merge(orders, customers, on="customer_id", how="left")
print(merged)
print(f"\nRows with unknown customer (NaN name): {merged['name'].isna().sum()}")


print("\n" + "=" * 55)
print("Step 2: INNER JOIN → add product prices")
print("=" * 55)

full = pd.merge(merged, product_prices, on="product", how="inner")
print(full[["order_id", "product", "quantity", "price", "discount", "name", "tier"]])


print("\n" + "=" * 55)
print("Step 3: Handle missing values")
print("=" * 55)

# Missing discount → assume 0 (no discount applied)
full["discount"] = full["discount"].fillna(0.0)

# Missing customer name → "Unknown Customer"
full["name"] = full["name"].fillna("Unknown Customer")
full["tier"] = full["tier"].fillna("standard")

print(f"NaN count after fillna: {full.isna().sum().sum()}")
assert full.isna().sum().sum() == 0, "Should have no missing values"


print("\n" + "=" * 55)
print("Step 4: Compute derived columns")
print("=" * 55)

full["subtotal"]      = full["quantity"] * full["price"]
full["discount_amt"]  = (full["subtotal"] * full["discount"]).round(2)
full["total_due"]     = (full["subtotal"] - full["discount_amt"]).round(2)
full["tier_bonus"]    = np.where(full["tier"] == "gold", full["total_due"] * 0.05, 0)

print(full[["order_id", "name", "tier", "product", "subtotal",
            "discount_amt", "total_due", "tier_bonus"]].to_string(index=False))


print("\n" + "=" * 55)
print("Step 5: GroupBy summary")
print("=" * 55)

by_customer = (
    full.groupby(["customer_id", "name", "tier"])
    .agg(
        total_orders=("order_id",  "count"),
        total_spent =("total_due", "sum"),
        avg_order   =("total_due", "mean"),
        total_bonus =("tier_bonus","sum"),
    )
    .round(2)
    .reset_index()
    .sort_values("total_spent", ascending=False)
)
print(by_customer.to_string(index=False))

# Assertions
assert full["discount"].isna().sum() == 0
assert "total_due" in full.columns
assert full["total_due"].min() >= 0
assert by_customer["total_orders"].sum() == len(full)

best_customer = by_customer.iloc[0]["name"]
print(f"\nBest customer: {best_customer} (${by_customer.iloc[0]['total_spent']:.2f})")
print("\nAll assertions passed!")
