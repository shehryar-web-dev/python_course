"""
Exercise 03 — Top-N Most Common Values after Normalizing Strings

Goal: given a messy text column, normalize it and find the top 10 values.

Steps:
  1. Strip whitespace
  2. Lowercase
  3. Fix common misspellings / abbreviations with a mapping dict
  4. Count value frequencies
  5. Return top 10 as a DataFrame with count and percentage

Run: python exercise_03.py
"""
import pandas as pd
import numpy as np

# ── Messy data — typical real-world text column ───────────────
raw_cities = pd.Series([
    "New York",  "new york",  "NEW YORK",  "New York City",  "NYC",
    "nyc",       "N.Y.C.",    " New York ", "newyork",
    "Los Angeles", "LA",      "L.A.",       "los angeles",   "Los Angeles CA",
    "Chicago",   "chicago",   "CHICAGO",    "Chi-Town",
    "Houston",   "HOUSTON",   "houston",    "Houston TX",
    "Phoenix",   "phoenix",   "PHOENIX",
    "New York",  "NYC",       "LA",         "Chicago",       "Houston",
    "New York",  "New York",  "Los Angeles","Chicago",       "Phoenix",
    "Dallas",    "dallas",    "DALLAS",     "Dallas TX",
    "San Antonio", "san antonio", "SAN ANTONIO",
    "San Diego", "san diego", "San Diego CA",
    "New York",  "Los Angeles", "Chicago",  "Houston",       "Phoenix",
    "New York",  "NYC",       "new york",   "Chicago",       "LA",
])


def normalize_and_top_n(series: pd.Series, n: int = 10) -> pd.DataFrame:
    """
    Clean a text Series and return top-N values with counts.

    Steps:
      1. Strip whitespace
      2. Lowercase
      3. Apply alias mapping (abbreviations → canonical name)
      4. Count frequencies
      5. Compute percentage share
      6. Return top-N as DataFrame
    """
    # Step 1 & 2: strip + lowercase
    cleaned = series.str.strip().str.lower()

    # Step 3: alias mapping — handles common abbreviations & misspellings
    # Order matters: apply more specific before less specific
    alias_map = {
        # New York variants
        "nyc":             "new york",
        "n.y.c.":          "new york",
        "new york city":   "new york",
        "newyork":         "new york",
        # Los Angeles variants
        "la":              "los angeles",
        "l.a.":            "los angeles",
        "los angeles ca":  "los angeles",
        # Chicago variants
        "chi-town":        "chicago",
        # Houston variants
        "houston tx":      "houston",
        # Phoenix variants (none needed — already clean)
        # Dallas variants
        "dallas tx":       "dallas",
    }

    # Apply the mapping with .replace() — handles exact matches
    # For suffix removal ("Houston TX") we also strip trailing state codes
    cleaned = cleaned.replace(alias_map)

    # Remove trailing state abbreviations like "  ca" "  tx" etc.
    cleaned = cleaned.str.replace(r"\s+(ca|tx|ny|il|az)$", "", regex=True).str.strip()

    # Title-case for clean display
    canonical = cleaned.str.title()

    # Step 4 & 5: count + percentage
    counts = canonical.value_counts()
    pct    = (counts / len(series) * 100).round(1)

    result = pd.DataFrame({
        "city":       counts.index,
        "count":      counts.values,
        "percentage": pct.values,
    }).head(n)

    return result


# ── Run ───────────────────────────────────────────────────────
top10 = normalize_and_top_n(raw_cities, n=10)
print("Top 10 cities after normalization:")
print(top10.to_string(index=False))


# ── Assertions ────────────────────────────────────────────────
assert "New York" in top10["city"].values,    "New York should be top city"
assert "Los Angeles" in top10["city"].values, "LA should be in top 10"
assert "Chicago" in top10["city"].values,     "Chicago should be in top 10"
assert top10["count"].sum() <= len(raw_cities), "Counts can't exceed total rows"
assert top10["percentage"].sum() <= 100.1,    "Percentages can't exceed 100%"

ny_count = top10.loc[top10["city"] == "New York", "count"].iloc[0]
assert ny_count >= 10, f"Expected ≥10 New York entries, got {ny_count}"

# No duplicates in the result
assert top10["city"].nunique() == len(top10), "Duplicate cities in result!"

print(f"\nTop city: {top10.iloc[0]['city']} with {top10.iloc[0]['count']} occurrences "
      f"({top10.iloc[0]['percentage']}%)")
print("\nAll assertions passed!")

# Bonus: show which raw values mapped to "New York"
print("\nAll raw values that became 'New York':")
mask = raw_cities.str.strip().str.lower().replace({
    "nyc": "new york", "n.y.c.": "new york", "new york city": "new york",
    "newyork": "new york",
}) == "new york"
unique_raw = raw_cities[mask].unique()
print(f"  {unique_raw}")
