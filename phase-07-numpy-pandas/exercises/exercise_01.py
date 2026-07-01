"""
Exercise 01 — Moving Average with NumPy (no Pandas, no loop)

Goal: implement a moving average using ONLY NumPy operations.
Three approaches to try:
  A. np.cumsum trick (O(n), fastest)
  B. np.convolve (clean, library-backed)
  C. stride tricks (advanced — zero-copy sliding window)

Run: python exercise_01.py
"""
import numpy as np

prices = np.array([
    10.0, 12.5, 11.0, 14.0, 13.5, 16.0, 15.0, 18.5, 17.0, 20.0,
    19.5, 21.0, 22.5, 21.0, 23.0, 24.5, 23.0, 25.5, 24.0, 27.0,
], dtype=np.float64)


# ── Approach A: cumsum trick ──────────────────────────────────
def ma_cumsum(arr: np.ndarray, window: int) -> np.ndarray:
    """
    Running average using cumulative sum.
    Result length = len(arr) - window + 1
    """
    cumsum = np.cumsum(np.insert(arr, 0, 0.0))
    return (cumsum[window:] - cumsum[:-window]) / window


# ── Approach B: np.convolve ───────────────────────────────────
def ma_convolve(arr: np.ndarray, window: int) -> np.ndarray:
    """
    Convolution with a uniform kernel (box filter).
    "valid" mode returns only full-overlap results.
    """
    kernel = np.ones(window) / window
    return np.convolve(arr, kernel, mode="valid")


# ── Approach C: stride tricks (zero-copy view) ────────────────
def ma_stride(arr: np.ndarray, window: int) -> np.ndarray:
    """
    Uses np.lib.stride_tricks.sliding_window_view to create a
    2D view where each row is one window — no data copied.
    Then average each row.
    """
    windows = np.lib.stride_tricks.sliding_window_view(arr, window_shape=window)
    return windows.mean(axis=1)


# ── Tests ─────────────────────────────────────────────────────
window = 3

ma_a = ma_cumsum(prices, window)
ma_b = ma_convolve(prices, window)
ma_c = ma_stride(prices, window)

# All three should give identical results
assert np.allclose(ma_a, ma_b), "cumsum vs convolve mismatch"
assert np.allclose(ma_a, ma_c), "cumsum vs stride mismatch"

# Manual check: first value should be avg of first 3 prices
expected_first = (prices[0] + prices[1] + prices[2]) / 3
assert abs(ma_a[0] - expected_first) < 1e-10, f"Expected {expected_first}, got {ma_a[0]}"

print(f"Prices:       {prices}")
print(f"MA({window}) cumsum:   {ma_a.round(2)}")
print(f"MA({window}) convolve: {ma_b.round(2)}")
print(f"MA({window}) stride:   {ma_c.round(2)}")
print(f"\nAll three match: ✓")

# Exponential moving average (bonus — uses a loop but NumPy-ish)
def ema(arr: np.ndarray, alpha: float = 0.3) -> np.ndarray:
    """
    Exponential moving average: recent values get higher weight.
    alpha=1 → no smoothing; alpha→0 → more smoothing.
    """
    result = np.empty_like(arr)
    result[0] = arr[0]
    for i in range(1, len(arr)):
        result[i] = alpha * arr[i] + (1 - alpha) * result[i - 1]
    return result

ema_values = ema(prices, alpha=0.3)
print(f"\nEMA(α=0.3):   {ema_values.round(2)}")
print("\nAll exercise assertions passed!")
