# ============================================================
# EXERCISE 2 — Decorator: @retry with configurable args
# ============================================================
# Build a production-grade retry decorator:
#
#   @retry(times=3, delay=0.5, exceptions=(ValueError, IOError))
#   def flaky_function():
#       ...
#
# Requirements:
#   1. Retry `times` times before giving up
#   2. Wait `delay` seconds between retries
#   3. Only retry on the specified exception types
#   4. Re-raise the LAST exception if all retries fail
#   5. Print a message on each retry: "Attempt N/3 failed: <error>. Retrying..."
#   6. Use functools.wraps to preserve function metadata
# ============================================================
import time
import functools


def retry(times=3, delay=0, exceptions=(Exception,)):
    # YOUR CODE HERE
    # Remember: 3 levels of nesting for decorators with args
    pass


# ── Tests ────────────────────────────────────────────────────
if __name__ == "__main__":
    call_count = 0

    @retry(times=3, delay=0, exceptions=(ValueError,))
    def fails_twice():
        """Fails the first two calls, succeeds on the third."""
        global call_count
        call_count += 1
        if call_count < 3:
            raise ValueError(f"Not ready yet (call #{call_count})")
        return "success"

    result = fails_twice()
    assert result == "success", f"Got {result}"
    assert call_count == 3, f"Expected 3 calls, got {call_count}"

    # Verify functools.wraps preserved metadata
    assert fails_twice.__name__ == "fails_twice", "functools.wraps not applied"
    assert fails_twice.__doc__ == "Fails the first two calls, succeeds on the third."

    # Non-matching exception should NOT be retried — should raise immediately
    @retry(times=3, exceptions=(ValueError,))
    def raises_type_error():
        raise TypeError("wrong type")

    try:
        raises_type_error()
        assert False, "Should have raised"
    except TypeError:
        pass   # correct — TypeError not in exceptions list, raised immediately
    except ValueError:
        assert False, "Should not have raised ValueError"

    # All retries exhausted — last exception should propagate
    @retry(times=2, exceptions=(RuntimeError,))
    def always_fails():
        raise RuntimeError("always broken")

    try:
        always_fails()
        assert False, "Should have raised after retries"
    except RuntimeError as e:
        assert str(e) == "always broken"

    print("✓ All tests passed!")
