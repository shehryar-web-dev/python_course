# ============================================================
# EXERCISE 3 — Async with timeout + fallback
# ============================================================
# Build an async function that:
# 1. Tries to fetch data from a "primary" source
# 2. If it times out, falls back to a "secondary" source
# 3. If both fail or time out, returns a cached/default value
# 4. All three operations run with a configurable timeout
#
# This is a real resilience pattern used in production systems.
#
# Run: python exercise_03.py
# ============================================================
import asyncio
import time


# ── Simulated data sources ───────────────────────────────────

async def primary_source(item_id: int) -> dict:
    """Fast normally, but sometimes slow or raises."""
    if item_id == 1:
        await asyncio.sleep(0.05)
        return {"id": item_id, "source": "primary", "data": "fast data"}
    elif item_id == 2:
        await asyncio.sleep(2.0)   # too slow — will time out
        return {"id": item_id, "source": "primary", "data": "slow data"}
    else:
        raise ConnectionError("Primary source unreachable")

async def secondary_source(item_id: int) -> dict:
    """Slower but more reliable."""
    if item_id == 3:
        raise RuntimeError("Secondary also down")
    await asyncio.sleep(0.15)
    return {"id": item_id, "source": "secondary", "data": "fallback data"}

CACHE = {1: {"id": 1, "source": "cache", "data": "cached data"}}


# ── Your implementation ──────────────────────────────────────

async def fetch_with_fallback(
    item_id: int,
    timeout: float = 0.3,
) -> dict:
    """
    Fetch item_id with this fallback chain:
    1. Try primary_source() — if timeout or error, go to step 2
    2. Try secondary_source() — if timeout or error, go to step 3
    3. Return cached value if available, else return {"source": "default", "data": None}

    Each step should use the same `timeout` value.
    Log each fallback with print() so we can see what happened.
    """
    # YOUR CODE HERE
    pass


# ── Tests ────────────────────────────────────────────────────

async def test_primary_succeeds():
    """item_id=1: primary is fast — should return primary result."""
    result = await fetch_with_fallback(1, timeout=0.3)
    print(f"item 1: {result}")
    assert result["source"] == "primary", f"Expected primary, got {result['source']}"
    print("✓ primary success\n")


async def test_primary_timeout_secondary_succeeds():
    """item_id=2: primary times out (2s > 0.3s timeout) — should fall back to secondary."""
    start = time.perf_counter()
    result = await fetch_with_fallback(2, timeout=0.3)
    elapsed = time.perf_counter() - start
    print(f"item 2: {result} (took {elapsed:.2f}s)")
    assert result["source"] == "secondary", f"Expected secondary, got {result['source']}"
    assert elapsed < 1.0, f"Should not wait for primary's full 2s, took {elapsed:.2f}s"
    print("✓ primary timeout → secondary fallback\n")


async def test_both_fail_returns_default():
    """item_id=3: both primary (error) and secondary (error) fail — return default."""
    result = await fetch_with_fallback(3, timeout=0.3)
    print(f"item 3: {result}")
    assert result["source"] in ("cache", "default"), f"Expected cache or default, got {result}"
    print("✓ both fail → default/cache\n")


if __name__ == "__main__":
    asyncio.run(test_primary_succeeds())
    asyncio.run(test_primary_timeout_secondary_succeeds())
    asyncio.run(test_both_fail_returns_default())
    print("All tests passed!")
