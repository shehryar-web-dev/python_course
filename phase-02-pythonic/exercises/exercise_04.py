# ============================================================
# EXERCISE 4 — @timed context manager
# ============================================================
# Implement a context manager `timed(label)` using
# @contextlib.contextmanager that:
#   1. Records the start time when entering the block
#   2. Prints "{label}: {elapsed:.4f}s" when exiting
#   3. Works even if the body raises an exception
#      (time is still printed before the exception propagates)
#   4. Yields the start time (so the body can access it if needed)
#
# Then implement a `@timeit` DECORATOR version of the same thing
# that wraps a function and prints its execution time.
#
# BONUS: Make @timeit optionally accept a label:
#   @timeit           ← uses function name as label
#   @timeit("custom label")  ← uses custom label
# ============================================================
import contextlib
import time


@contextlib.contextmanager
def timed(label: str):
    # YOUR CODE HERE
    pass


def timeit(fn_or_label):
    # YOUR CODE HERE
    # Hint: check isinstance(fn_or_label, str) to detect if called with a label
    pass


# ── Tests ────────────────────────────────────────────────────
if __name__ == "__main__":
    # Context manager
    with timed("sleep test") as start:
        time.sleep(0.01)
        assert isinstance(start, float)
    # Should print: sleep test: 0.01xxs

    # Context manager with exception still prints time
    try:
        with timed("error test"):
            time.sleep(0.01)
            raise ValueError("oops")
    except ValueError:
        pass
    # Should still print: error test: 0.01xxs

    # Decorator without label — uses function name
    @timeit
    def slow():
        time.sleep(0.01)
        return 42

    result = slow()
    assert result == 42
    # Should print: slow: 0.01xxs

    # Decorator with custom label
    @timeit("my custom label")
    def another():
        time.sleep(0.01)
        return "done"

    result = another()
    assert result == "done"
    # Should print: my custom label: 0.01xxs

    print("✓ All tests passed!")
