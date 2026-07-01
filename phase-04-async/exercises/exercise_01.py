# ============================================================
# EXERCISE 1 — Sequential vs Concurrent Timing
# ============================================================
# Implement both approaches and measure the time difference.
# This makes the concurrency benefit tangible and concrete.
#
# Run: python exercise_01.py
# ============================================================
import asyncio
import time


async def simulate_api_call(endpoint: str, delay: float) -> dict:
    """Simulates a slow API call."""
    await asyncio.sleep(delay)
    return {"endpoint": endpoint, "delay": delay, "data": f"result from {endpoint}"}


ENDPOINTS = [
    ("users",    0.4),
    ("products", 0.3),
    ("orders",   0.5),
    ("reviews",  0.2),
    ("inventory",0.6),
]


async def sequential_fetch() -> list[dict]:
    """
    TASK: Fetch all endpoints sequentially (one after another).
    Return a list of all results.
    Expected time: sum of all delays (~2.0s)
    """
    # YOUR CODE HERE
    pass


async def concurrent_fetch() -> list[dict]:
    """
    TASK: Fetch all endpoints concurrently using asyncio.gather().
    Return a list of all results in the SAME ORDER as ENDPOINTS.
    Expected time: max delay (~0.6s)
    """
    # YOUR CODE HERE
    pass


async def rate_limited_fetch(max_concurrent: int = 2) -> list[dict]:
    """
    TASK: Fetch all endpoints with a max of `max_concurrent` at once.
    Use asyncio.Semaphore to limit concurrency.
    Return a list of all results.
    Expected time: between sequential and fully concurrent
    """
    # YOUR CODE HERE
    pass


async def main():
    print("=" * 50)

    print("\n1. Sequential:")
    start = time.perf_counter()
    results = await sequential_fetch()
    elapsed = time.perf_counter() - start
    assert results is not None and len(results) == 5, "Should return 5 results"
    print(f"   Time: {elapsed:.2f}s  (expected ~2.0s)")

    print("\n2. Concurrent (gather):")
    start = time.perf_counter()
    results = await concurrent_fetch()
    elapsed = time.perf_counter() - start
    assert results is not None and len(results) == 5, "Should return 5 results"
    assert results[0]["endpoint"] == "users", "Order should match ENDPOINTS order"
    print(f"   Time: {elapsed:.2f}s  (expected ~0.6s)")

    print("\n3. Rate-limited (max 2 concurrent):")
    start = time.perf_counter()
    results = await rate_limited_fetch(max_concurrent=2)
    elapsed = time.perf_counter() - start
    assert results is not None and len(results) == 5, "Should return 5 results"
    print(f"   Time: {elapsed:.2f}s  (expected between 0.6s and 2.0s)")

    print("\n✓ All assertions passed!")


if __name__ == "__main__":
    asyncio.run(main())
