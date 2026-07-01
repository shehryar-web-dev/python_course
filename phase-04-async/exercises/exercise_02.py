# ============================================================
# EXERCISE 2 — Async Rate Limiter
# ============================================================
# Implement a reusable RateLimiter class that limits operations
# to N calls per second using asyncio.
#
# This is a real pattern used in API clients to avoid hitting
# rate limits on services like OpenAI, GitHub, Stripe, etc.
#
# Run: python exercise_02.py
# ============================================================
import asyncio
import time


class RateLimiter:
    """
    Limits async operations to `rate` calls per `period` seconds.

    Usage:
        limiter = RateLimiter(rate=5, period=1.0)  # 5 calls/second
        async with limiter:
            await make_api_call()

    Requirements:
    1. Uses asyncio.Semaphore internally to limit concurrency
    2. Tracks when each slot was last used
    3. If all slots are in use, waits until the oldest slot is
       available again (i.e., period has elapsed since its last use)
    4. Thread-safe within asyncio (no threading needed)
    """

    def __init__(self, rate: int, period: float = 1.0) -> None:
        self.rate = rate
        self.period = period
        # YOUR CODE HERE — initialize any state you need

    async def __aenter__(self) -> "RateLimiter":
        # YOUR CODE HERE — acquire a slot, wait if rate exceeded
        pass

    async def __aexit__(self, *args: object) -> None:
        # YOUR CODE HERE — release the slot, record timestamp
        pass


# ── Tests ────────────────────────────────────────────────────
async def make_api_call(call_id: int, limiter: RateLimiter) -> float:
    """Simulated API call — returns its start timestamp."""
    async with limiter:
        timestamp = time.perf_counter()
        print(f"  Call {call_id:2d} at t={timestamp:.3f}s")
        await asyncio.sleep(0.01)   # simulate fast API call
        return timestamp


async def test_rate_limiter():
    print("Test: 10 calls with rate limit of 3/second")
    limiter = RateLimiter(rate=3, period=1.0)

    start = time.perf_counter()
    tasks = [make_api_call(i, limiter) for i in range(10)]
    timestamps = await asyncio.gather(*tasks)
    total = time.perf_counter() - start

    # With 3 calls/second, 10 calls should take ~3 seconds minimum
    print(f"\nTotal time: {total:.2f}s")
    assert total >= 2.5, f"Expected at least 2.5s for 10 calls at 3/s, got {total:.2f}s"

    # Calls should be grouped — no more than 3 per second window
    timestamps = sorted(timestamps)
    for i in range(len(timestamps) - 3):
        window = timestamps[i + 3] - timestamps[i]
        assert window >= 0.9, (
            f"3 calls within {window:.3f}s — rate limit exceeded!"
        )

    print("✓ Rate limiting works correctly!")


async def test_burst():
    """3 calls/s limit, but only 3 calls total — should be nearly instant."""
    print("\nTest: 3 calls at 3/second limit (should be fast)")
    limiter = RateLimiter(rate=3, period=1.0)
    start = time.perf_counter()
    await asyncio.gather(*[make_api_call(i, limiter) for i in range(3)])
    elapsed = time.perf_counter() - start
    assert elapsed < 0.5, f"3 calls within limit should be fast, took {elapsed:.2f}s"
    print(f"✓ Burst of 3: {elapsed:.2f}s (no waiting needed)")


if __name__ == "__main__":
    asyncio.run(test_rate_limiter())
    asyncio.run(test_burst())
