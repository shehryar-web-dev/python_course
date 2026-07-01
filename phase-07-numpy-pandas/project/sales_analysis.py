"""
Phase 7 Project — Sales Data Analysis Report

Goal: Real end-to-end data analysis pipeline:
  1. Generate a realistic synthetic dataset (no download needed)
  2. Clean data (handle missing values, fix dtypes, remove outliers)
  3. Explore and compute key business metrics
  4. Find insights with groupby, merge, pivot
  5. Visualize results
  6. Export findings to CSV + plot PNG

Run: python sales_analysis.py
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

print("=" * 65)
print("PHASE 7 PROJECT — Sales Analysis Report")
print("=" * 65)


# ─────────────────────────────────────────────────────────────
# STEP 1: Generate Dataset
# ─────────────────────────────────────────────────────────────
print("\n[1/6] Generating dataset...")

rng = np.random.default_rng(seed=99)
N = 2000

regions   = ["North", "South", "East", "West"]
products  = ["Laptop", "Phone", "Tablet", "Monitor", "Keyboard"]
channels  = ["Online", "Retail", "Partner"]
reps      = [f"Rep_{i:02d}" for i in range(1, 21)]

base_prices = {"Laptop": 1200, "Phone": 800, "Tablet": 500,
               "Monitor": 350, "Keyboard": 120}
base_costs  = {"Laptop": 750,  "Phone": 500, "Tablet": 280,
               "Monitor": 190, "Keyboard": 60}

product_col  = rng.choice(products, size=N, p=[0.2, 0.3, 0.2, 0.15, 0.15])
region_col   = rng.choice(regions, size=N)
channel_col  = rng.choice(channels, size=N, p=[0.5, 0.35, 0.15])
rep_col      = rng.choice(reps, size=N)

raw = pd.DataFrame({
    "date":      pd.to_datetime(
        rng.integers(
            pd.Timestamp("2025-01-01").value,
            pd.Timestamp("2025-12-31").value,
            size=N,
        )
    ),
    "product":   product_col,
    "region":    region_col,
    "channel":   channel_col,
    "rep":       rep_col,
    "quantity":  rng.integers(1, 15, size=N),
    "unit_price": np.array([
        base_prices[p] * (1 + rng.normal(0, 0.1))
        for p in product_col
    ]).round(2),
    "unit_cost":  np.array([
        base_costs[p] * (1 + rng.normal(0, 0.05))
        for p in product_col
    ]).round(2),
    "discount_pct": rng.choice([0, 5, 10, 15, 20], size=N,
                                p=[0.5, 0.2, 0.15, 0.1, 0.05]),
    "returned":  rng.choice([False, True], size=N, p=[0.92, 0.08]),
})

# Inject missing values (realistic dirty data)
for col, pct in [("unit_price", 0.02), ("discount_pct", 0.03), ("rep", 0.01)]:
    mask = rng.random(N) < pct
    raw.loc[mask, col] = np.nan

print(f"  Raw shape: {raw.shape}")
print(f"  Missing values:\n{raw.isna().sum()[raw.isna().sum() > 0].to_string()}")


# ─────────────────────────────────────────────────────────────
# STEP 2: Clean Data
# ─────────────────────────────────────────────────────────────
print("\n[2/6] Cleaning data...")

df = raw.copy()

# Fill missing prices with median price for that product
df["unit_price"] = df.groupby("product")["unit_price"].transform(
    lambda s: s.fillna(s.median())
)

# Fill missing discount with 0 (assume no discount if not recorded)
df["discount_pct"] = df["discount_pct"].fillna(0)

# Fill missing rep with "Unknown"
df["rep"] = df["rep"].fillna("Unknown")

# Remove outliers: unit_price more than 3 std from product mean
price_stats = df.groupby("product")["unit_price"].agg(["mean", "std"])
df = df.merge(price_stats, on="product")
mask = np.abs(df["unit_price"] - df["mean"]) <= 3 * df["std"]
df = df[mask].drop(columns=["mean", "std"]).copy()

# Verify clean
assert df.isna().sum().sum() == 0, "Still has missing values!"
print(f"  Clean shape: {df.shape}  (removed {N - len(df)} outlier rows)")


# ─────────────────────────────────────────────────────────────
# STEP 3: Feature Engineering
# ─────────────────────────────────────────────────────────────
print("\n[3/6] Engineering features...")

df["revenue"]  = df["quantity"] * df["unit_price"] * (1 - df["discount_pct"] / 100)
df["cost"]     = df["quantity"] * df["unit_cost"]
df["profit"]   = df["revenue"] - df["cost"]
df["margin"]   = df["profit"] / df["revenue"] * 100  # %
df["month"]    = df["date"].dt.to_period("M")
df["quarter"]  = df["date"].dt.to_period("Q")
df["weekday"]  = df["date"].dt.day_name()

# Exclude returned orders from revenue/profit metrics
df_sales = df[~df["returned"]].copy()
print(f"  Returned orders excluded: {df['returned'].sum()} ({df['returned'].mean()*100:.1f}%)")


# ─────────────────────────────────────────────────────────────
# STEP 4: Key Metrics & Insights
# ─────────────────────────────────────────────────────────────
print("\n[4/6] Computing insights...")

total_revenue = df_sales["revenue"].sum()
total_profit  = df_sales["profit"].sum()
avg_margin    = df_sales["margin"].mean()
n_orders      = len(df_sales)

print(f"\n  {'─'*45}")
print(f"  KEY METRICS (2025)")
print(f"  {'─'*45}")
print(f"  Total Revenue:    ${total_revenue:>12,.0f}")
print(f"  Total Profit:     ${total_profit:>12,.0f}")
print(f"  Avg Gross Margin: {avg_margin:>11.1f}%")
print(f"  Total Orders:     {n_orders:>12,}")
print(f"  Avg Order Value:  ${df_sales['revenue'].mean():>11,.0f}")
print(f"  {'─'*45}")

# Revenue by product
by_product = (
    df_sales.groupby("product")
    .agg(revenue=("revenue","sum"), profit=("profit","sum"),
         orders=("revenue","count"), margin=("margin","mean"))
    .round(2)
    .sort_values("revenue", ascending=False)
)
by_product["revenue_share"] = (by_product["revenue"] / total_revenue * 100).round(1)
print(f"\n  REVENUE BY PRODUCT:\n{by_product.to_string()}")

# Revenue by region
by_region = (
    df_sales.groupby("region")["revenue"]
    .sum()
    .sort_values(ascending=False)
)
print(f"\n  REVENUE BY REGION:\n{by_region.to_string()}")

# Monthly trend
monthly = (
    df_sales.groupby("month")
    .agg(revenue=("revenue","sum"), profit=("profit","sum"))
    .reset_index()
)
best_month  = monthly.loc[monthly["revenue"].idxmax(), "month"]
worst_month = monthly.loc[monthly["revenue"].idxmin(), "month"]
print(f"\n  Best month:  {best_month}  (${monthly['revenue'].max():,.0f})")
print(f"  Worst month: {worst_month}  (${monthly['revenue'].min():,.0f})")

# Top 5 reps
top_reps = (
    df_sales[df_sales["rep"] != "Unknown"]
    .groupby("rep")["revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
)
print(f"\n  TOP 5 SALES REPS:\n{top_reps.to_string()}")

# Channel performance
channel_perf = (
    df_sales.groupby("channel")
    .agg(revenue=("revenue","sum"), margin=("margin","mean"), orders=("revenue","count"))
    .round(2)
    .sort_values("revenue", ascending=False)
)
print(f"\n  BY CHANNEL:\n{channel_perf.to_string()}")


# ─────────────────────────────────────────────────────────────
# STEP 5: Visualizations
# ─────────────────────────────────────────────────────────────
print("\n[5/6] Creating visualizations...")

fig = plt.figure(figsize=(16, 12))
fig.suptitle("2025 Sales Analysis Report", fontsize=16, fontweight="bold", y=0.98)

# 1. Monthly revenue trend
ax1 = fig.add_subplot(3, 3, 1)
monthly_vals = monthly.set_index(monthly["month"].astype(str))["revenue"]
ax1.plot(range(len(monthly_vals)), monthly_vals.values / 1000,
         marker="o", color="steelblue", linewidth=2)
ax1.fill_between(range(len(monthly_vals)), monthly_vals.values / 1000, alpha=0.2, color="steelblue")
ax1.set_title("Monthly Revenue (K$)", fontweight="bold")
ax1.set_xticks(range(0, len(monthly_vals), 2))
ax1.set_xticklabels([monthly_vals.index[i] for i in range(0, len(monthly_vals), 2)],
                     rotation=45, fontsize=7)
ax1.grid(True, alpha=0.3)

# 2. Revenue by product (horizontal bar)
ax2 = fig.add_subplot(3, 3, 2)
colors = ["#2196F3", "#4CAF50", "#FF9800", "#E91E63", "#9C27B0"]
ax2.barh(by_product.index, by_product["revenue"] / 1000, color=colors)
ax2.set_title("Revenue by Product (K$)", fontweight="bold")
ax2.set_xlabel("Revenue ($K)")

# 3. Profit margin by product
ax3 = fig.add_subplot(3, 3, 3)
ax3.bar(by_product.index, by_product["margin"], color=colors)
ax3.set_title("Gross Margin % by Product", fontweight="bold")
ax3.set_ylabel("Margin %")
ax3.set_ylim(0, 60)
for i, (prod, row) in enumerate(by_product.iterrows()):
    ax3.text(i, row["margin"] + 0.5, f"{row['margin']:.1f}%", ha="center", fontsize=8)
ax3.tick_params(axis="x", rotation=15)

# 4. Revenue by region (pie)
ax4 = fig.add_subplot(3, 3, 4)
ax4.pie(by_region.values, labels=by_region.index, autopct="%1.1f%%",
        colors=["#42A5F5", "#66BB6A", "#FFA726", "#EF5350"])
ax4.set_title("Revenue Share by Region", fontweight="bold")

# 5. Channel comparison
ax5 = fig.add_subplot(3, 3, 5)
x = np.arange(len(channel_perf))
width = 0.35
ax5.bar(x - width/2, channel_perf["revenue"] / 1000, width, label="Revenue ($K)", color="steelblue")
ax5_twin = ax5.twinx()
ax5_twin.bar(x + width/2, channel_perf["margin"], width, label="Margin %", color="orange", alpha=0.7)
ax5.set_xticks(x)
ax5.set_xticklabels(channel_perf.index)
ax5.set_title("Channel: Revenue & Margin", fontweight="bold")
ax5.set_ylabel("Revenue ($K)", color="steelblue")
ax5_twin.set_ylabel("Margin %", color="orange")

# 6. Discount impact on margin
ax6 = fig.add_subplot(3, 3, 6)
discount_margin = df_sales.groupby("discount_pct")["margin"].mean()
ax6.bar(discount_margin.index.astype(str), discount_margin.values, color="teal")
ax6.set_title("Avg Margin by Discount Level", fontweight="bold")
ax6.set_xlabel("Discount %")
ax6.set_ylabel("Avg Margin %")

# 7. Weekly sales pattern
ax7 = fig.add_subplot(3, 3, 7)
weekday_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
weekday_rev = df_sales.groupby("weekday")["revenue"].sum().reindex(weekday_order)
ax7.bar(range(7), weekday_rev.values / 1000,
        color=["steelblue"]*5 + ["orange"]*2)
ax7.set_xticks(range(7))
ax7.set_xticklabels(["Mon","Tue","Wed","Thu","Fri","Sat","Sun"])
ax7.set_title("Revenue by Day of Week (K$)", fontweight="bold")
ax7.set_ylabel("Revenue ($K)")

# 8. Top reps
ax8 = fig.add_subplot(3, 3, 8)
top10 = df_sales[df_sales["rep"] != "Unknown"].groupby("rep")["revenue"].sum().sort_values().tail(10)
ax8.barh(top10.index, top10.values / 1000, color="steelblue")
ax8.set_title("Top 10 Sales Reps ($K)", fontweight="bold")
ax8.set_xlabel("Revenue ($K)")

# 9. Revenue vs Profit scatter by product
ax9 = fig.add_subplot(3, 3, 9)
for i, (prod, row) in enumerate(by_product.iterrows()):
    ax9.scatter(row["revenue"]/1000, row["profit"]/1000, s=row["orders"],
                color=colors[i], alpha=0.8, label=prod)
ax9.set_xlabel("Revenue ($K)")
ax9.set_ylabel("Profit ($K)")
ax9.set_title("Revenue vs Profit (bubble=orders)", fontweight="bold")
ax9.legend(fontsize=7)

plt.tight_layout(rect=[0, 0, 1, 0.96])
plot_path = OUTPUT_DIR / "sales_dashboard.png"
plt.savefig(plot_path, dpi=130, bbox_inches="tight")
plt.close()
print(f"  Saved: {plot_path}")


# ─────────────────────────────────────────────────────────────
# STEP 6: Export
# ─────────────────────────────────────────────────────────────
print("\n[6/6] Exporting results...")

by_product.to_csv(OUTPUT_DIR / "product_summary.csv")
by_region.to_csv(OUTPUT_DIR / "region_summary.csv")
monthly.to_csv(OUTPUT_DIR / "monthly_trend.csv", index=False)
channel_perf.to_csv(OUTPUT_DIR / "channel_performance.csv")
df_sales.to_csv(OUTPUT_DIR / "clean_sales.csv", index=False)

print(f"  Exported 5 CSV files to {OUTPUT_DIR}/")

print("\n" + "=" * 65)
print("ANALYSIS COMPLETE")
print("=" * 65)
print(f"  Revenue:  ${total_revenue:,.0f}")
print(f"  Profit:   ${total_profit:,.0f}  ({total_profit/total_revenue*100:.1f}% margin)")
print(f"  Top product: {by_product.index[0]} (${by_product['revenue'].iloc[0]:,.0f})")
print(f"  Top region:  {by_region.index[0]} (${by_region.iloc[0]:,.0f})")
print(f"  Check output/ for charts and CSV exports.")
