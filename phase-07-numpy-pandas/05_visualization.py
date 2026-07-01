"""
Phase 7 — Lesson 5: Data Visualization

Three libraries, three use cases:
  matplotlib — low-level, full control (like HTML Canvas)
  seaborn    — statistical plots on top of matplotlib (like Recharts)
  plotly     — interactive charts in browser (like Chart.js)

Install: uv add matplotlib seaborn plotly

This lesson saves PNGs instead of showing interactive windows,
so it works without a display server.
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")   # non-interactive backend — saves files instead of opening windows
import matplotlib.pyplot as plt

try:
    import seaborn as sns
    HAS_SEABORN = True
except ImportError:
    HAS_SEABORN = False
    print("Install seaborn: uv add seaborn")

OUTPUT_DIR = "."   # saves plots to current directory

# ── Dataset ───────────────────────────────────────────────────
rng = np.random.default_rng(42)
n = 300
data = pd.DataFrame({
    "age":     rng.integers(22, 65, size=n),
    "salary":  rng.normal(80000, 25000, size=n).clip(30000, 200000),
    "dept":    rng.choice(["Engineering", "Sales", "Marketing", "HR"], size=n,
                          p=[0.4, 0.3, 0.2, 0.1]),
    "years":   rng.integers(0, 20, size=n),
    "rating":  rng.choice([1, 2, 3, 4, 5], size=n, p=[0.05, 0.10, 0.25, 0.40, 0.20]),
})
data["salary"] = (data["salary"] + data["years"] * 2000).round(-2)


# ── 1. matplotlib — the foundation ───────────────────────────
print("=" * 60)
print("1. MATPLOTLIB — low-level API")
print("=" * 60)

fig, axes = plt.subplots(2, 2, figsize=(12, 8))
fig.suptitle("Employee Data Dashboard", fontsize=14, fontweight="bold")

# Plot 1: histogram
axes[0, 0].hist(data["salary"], bins=30, color="steelblue", edgecolor="white", alpha=0.8)
axes[0, 0].set_title("Salary Distribution")
axes[0, 0].set_xlabel("Salary ($)")
axes[0, 0].set_ylabel("Count")
axes[0, 0].axvline(data["salary"].mean(), color="red", linestyle="--", label=f"Mean: ${data['salary'].mean():,.0f}")
axes[0, 0].legend()

# Plot 2: scatter
scatter_colors = {"Engineering": "blue", "Sales": "green", "Marketing": "orange", "HR": "red"}
for dept, group in data.groupby("dept"):
    axes[0, 1].scatter(group["years"], group["salary"], label=dept,
                       alpha=0.5, s=20, color=scatter_colors[dept])
axes[0, 1].set_title("Salary vs Experience")
axes[0, 1].set_xlabel("Years of Experience")
axes[0, 1].set_ylabel("Salary ($)")
axes[0, 1].legend(fontsize=8)

# Plot 3: bar chart — mean salary by dept
dept_salary = data.groupby("dept")["salary"].mean().sort_values()
bars = axes[1, 0].barh(dept_salary.index, dept_salary.values, color="teal")
axes[1, 0].set_title("Avg Salary by Department")
axes[1, 0].set_xlabel("Average Salary ($)")
for bar, val in zip(bars, dept_salary.values):
    axes[1, 0].text(val + 500, bar.get_y() + bar.get_height()/2,
                    f"${val:,.0f}", va="center", fontsize=8)

# Plot 4: line chart — salary trend by age bucket
data["age_bucket"] = pd.cut(data["age"], bins=range(20, 70, 5), right=False)
age_salary = data.groupby("age_bucket", observed=True)["salary"].mean()
axes[1, 1].plot(range(len(age_salary)), age_salary.values, marker="o", color="purple")
axes[1, 1].set_xticks(range(len(age_salary)))
axes[1, 1].set_xticklabels([str(b) for b in age_salary.index], rotation=45, fontsize=7)
axes[1, 1].set_title("Avg Salary by Age Group")
axes[1, 1].set_ylabel("Avg Salary ($)")
axes[1, 1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/plot_01_dashboard.png", dpi=120, bbox_inches="tight")
plt.close()
print("Saved: plot_01_dashboard.png")


# ── 2. seaborn — statistical plots ───────────────────────────
print("\n" + "=" * 60)
print("2. SEABORN — statistical visualization")
print("=" * 60)

if HAS_SEABORN:
    sns.set_theme(style="whitegrid", palette="husl")
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle("Seaborn Statistical Plots", fontsize=14)

    # Boxplot — distribution per group
    sns.boxplot(data=data, x="dept", y="salary", ax=axes[0, 0])
    axes[0, 0].set_title("Salary Distribution by Dept")
    axes[0, 0].tick_params(axis="x", rotation=15)

    # Violin plot — shows distribution shape
    sns.violinplot(data=data, x="dept", y="salary", ax=axes[0, 1])
    axes[0, 1].set_title("Salary Violin Plot")
    axes[0, 1].tick_params(axis="x", rotation=15)

    # Heatmap — correlation matrix
    corr = data[["age", "salary", "years", "rating"]].corr()
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm",
                center=0, ax=axes[1, 0])
    axes[1, 0].set_title("Correlation Heatmap")

    # Count plot — like a histogram for categorical data
    sns.countplot(data=data, x="rating", hue="dept", ax=axes[1, 1])
    axes[1, 1].set_title("Rating Distribution by Dept")
    axes[1, 1].legend(fontsize=7)

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/plot_02_seaborn.png", dpi=120, bbox_inches="tight")
    plt.close()
    print("Saved: plot_02_seaborn.png")

    # Pairplot — show all pairwise relationships
    pair_data = data[["age", "salary", "years", "dept"]].sample(100, random_state=42)
    g = sns.pairplot(pair_data, hue="dept", diag_kind="kde", plot_kws={"alpha": 0.5})
    g.fig.suptitle("Pairplot", y=1.02)
    g.savefig(f"{OUTPUT_DIR}/plot_03_pairplot.png", dpi=100)
    plt.close()
    print("Saved: plot_03_pairplot.png")
else:
    print("Seaborn not installed — skipping")


# ── 3. matplotlib tips for AI/ML ─────────────────────────────
print("\n" + "=" * 60)
print("3. MATPLOTLIB PATTERNS FOR ML")
print("=" * 60)

# Training curve (loss over epochs)
epochs = np.arange(1, 51)
train_loss = 2.5 * np.exp(-epochs * 0.08) + rng.normal(0, 0.02, len(epochs))
val_loss   = 2.5 * np.exp(-epochs * 0.07) + rng.normal(0, 0.03, len(epochs)) + 0.1

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

ax1.plot(epochs, train_loss, label="Train Loss", color="blue")
ax1.plot(epochs, val_loss,   label="Val Loss",   color="orange")
ax1.set_xlabel("Epoch")
ax1.set_ylabel("Loss")
ax1.set_title("Training Curve")
ax1.legend()
ax1.grid(True, alpha=0.3)
# Mark where val loss is minimum (early stopping point)
best_epoch = np.argmin(val_loss) + 1
ax1.axvline(best_epoch, color="red", linestyle="--", alpha=0.7, label=f"Best epoch: {best_epoch}")
ax1.legend()

# Confusion matrix
cm = np.array([[45, 5,  2],
               [3,  38, 4],
               [1,  6,  46]])
labels = ["Cat", "Dog", "Bird"]

im = ax2.imshow(cm, cmap="Blues")
ax2.set_xticks(range(3))
ax2.set_yticks(range(3))
ax2.set_xticklabels(labels)
ax2.set_yticklabels(labels)
ax2.set_xlabel("Predicted")
ax2.set_ylabel("Actual")
ax2.set_title("Confusion Matrix")
for i in range(3):
    for j in range(3):
        ax2.text(j, i, str(cm[i, j]), ha="center", va="center",
                 color="white" if cm[i, j] > 30 else "black")
plt.colorbar(im, ax=ax2)

plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/plot_04_ml_charts.png", dpi=120, bbox_inches="tight")
plt.close()
print("Saved: plot_04_ml_charts.png")


# ── 4. Plotly overview ────────────────────────────────────────
print("\n" + "=" * 60)
print("4. PLOTLY — interactive charts (overview)")
print("=" * 60)

plotly_overview = """
Plotly creates interactive HTML charts — hover, zoom, pan.
Great for Jupyter notebooks and dashboards.

Install: uv add plotly

import plotly.express as px

# Scatter with hover
fig = px.scatter(data, x="years", y="salary", color="dept",
                 hover_data=["age", "rating"],
                 title="Salary vs Experience")
fig.show()                    # opens browser
fig.write_html("chart.html")  # save to file
fig.write_image("chart.png")  # save PNG (needs kaleido: uv add kaleido)

# Bar chart
fig = px.bar(dept_salary, title="Salary by Department")
fig.update_layout(showlegend=False)
fig.show()

# Animated chart (time dimension)
fig = px.scatter(gapminder, x="gdpPercap", y="lifeExp",
                 animation_frame="year", color="continent",
                 size="pop", log_x=True)
fig.show()

JS comparison:
  plotly.express ≈ Chart.js / D3.js with a much simpler API
  Plotly also has a React component (react-plotly.js)
"""
print(plotly_overview)


# ── 5. When to use which ─────────────────────────────────────
print("=" * 60)
print("5. WHEN TO USE WHICH")
print("=" * 60)

guide = """
matplotlib:
  ✅ Full control over every pixel
  ✅ Publication-quality static plots
  ✅ Embedding plots in PDFs / papers
  ✅ Custom ML visualizations (confusion matrices, training curves)

seaborn:
  ✅ Quick statistical plots with one line of code
  ✅ Pairplots, boxplots, violin plots, heatmaps
  ✅ Built-in grouping by a categorical column (hue=)
  ✅ Built on matplotlib — all plt.* calls still work

plotly:
  ✅ Interactive dashboards (hover, zoom)
  ✅ Jupyter notebooks where interactivity adds value
  ✅ Animations and animated time-series
  ✅ Sharing HTML files with non-technical stakeholders

Jupyter notebooks (for data exploration):
  uv add jupyter
  uv run jupyter lab
  → supports all three libraries inline in the browser
"""
print(guide)

print("Lesson 5 complete — see the project/ folder for the full analysis!")
