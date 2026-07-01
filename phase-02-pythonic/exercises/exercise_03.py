# ============================================================
# EXERCISE 3 — InfiniteCounter using Iterator Protocol
# ============================================================
# Implement a class `InfiniteCounter` that:
#   1. Starts at a given number (default 0)
#   2. Steps by a given amount (default 1)
#   3. Counts forever using __iter__ and __next__
#   4. Supports `in` operator via __contains__ (O(1) math check)
#   5. Supports `repr()` showing start and step
#
# Also implement `take(counter, n)` — a standalone function
# that returns the first n values as a list.
#
# BONUS: Add a `reset()` method that resets to the start value.
# ============================================================


class InfiniteCounter:
    # YOUR CODE HERE
    pass


def take(counter, n: int) -> list:
    """Return the first n values from an InfiniteCounter."""
    # YOUR CODE HERE
    pass


# ── Tests ────────────────────────────────────────────────────
if __name__ == "__main__":
    # Basic counting
    c = InfiniteCounter(start=0, step=1)
    assert take(c, 5) == [0, 1, 2, 3, 4]

    # Custom start and step
    c2 = InfiniteCounter(start=10, step=5)
    assert take(c2, 4) == [10, 15, 20, 25]

    # Negative step
    c3 = InfiniteCounter(start=100, step=-10)
    assert take(c3, 5) == [100, 90, 80, 70, 60]

    # __contains__ — O(1) math check, not iteration
    evens = InfiniteCounter(start=0, step=2)
    assert 100 in evens    # 100 is an even number starting at 0 with step 2
    assert 7 not in evens  # 7 is odd

    # __repr__
    c4 = InfiniteCounter(start=5, step=3)
    assert repr(c4) == "InfiniteCounter(start=5, step=3)"

    # BONUS: reset
    c5 = InfiniteCounter(start=1, step=1)
    take(c5, 3)        # advance it
    c5.reset()
    assert take(c5, 3) == [1, 2, 3]   # starts over

    # Multiple independent iterators from same counter
    c6 = InfiniteCounter(start=0, step=1)
    it1 = iter(c6)
    it2 = iter(c6)
    # each iterator is independent (or shared — your design choice,
    # but document which and make it consistent)

    print("✓ All tests passed!")
