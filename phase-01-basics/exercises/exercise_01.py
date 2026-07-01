# ============================================================
# EXERCISE 1 — Statistics Calculator
# ============================================================
# Write a function `describe(numbers)` that takes a list of
# numbers and returns a dict with:
#   {
#     "min": ...,
#     "max": ...,
#     "sum": ...,
#     "avg": ...,
#     "count": ...,
#   }
#
# Rules:
#   - Do NOT use built-in min(), max(), sum()
#   - Handle the case where the list is empty (return all zeros)
#   - Round avg to 2 decimal places
#
# Expected output:
#   describe([3, 1, 4, 1, 5, 9, 2, 6])
#   → {"min": 1, "max": 9, "sum": 31, "avg": 3.88, "count": 8}
#
#   describe([])
#   → {"min": 0, "max": 0, "sum": 0, "avg": 0, "count": 0}
# ============================================================


def describe(numbers: list) -> dict:
    # YOUR CODE HERE
    pass


# ── Manual Tests ─────────────────────────────────────────────
if __name__ == "__main__":
    result = describe([3, 1, 4, 1, 5, 9, 2, 6])
    print(result)
    assert result == {"min": 1, "max": 9, "sum": 31, "avg": 3.88, "count": 8}

    empty = describe([])
    print(empty)
    assert empty == {"min": 0, "max": 0, "sum": 0, "avg": 0, "count": 0}

    single = describe([42])
    print(single)
    assert single == {"min": 42, "max": 42, "sum": 42, "avg": 42.0, "count": 1}

    print("✓ All tests passed!")
