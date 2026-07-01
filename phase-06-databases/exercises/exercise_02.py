"""
Exercise 02 — Redis Cache Decorator for a FastAPI Endpoint

Goal: Implement a @cache(ttl=60) decorator that:
  1. Generates a cache key from the function name + arguments
  2. Checks Redis before hitting the "database"
  3. Stores the result in Redis with a TTL
  4. Works with FastAPI via Depends(get_redis)

Uses fakeredis — no Redis server needed.
Install: uv add fastapi httpx fakeredis

Run: python exercise_02.py
"""
import json
import time
import functools
from typing import Callable, Any

import fakeredis
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

app = FastAPI(title="Redis Cache Exercise")

# ── Redis dependency ──────────────────────────────────────────
_redis_client = fakeredis.FakeRedis(decode_responses=True)

def get_redis() -> fakeredis.FakeRedis:
    return _redis_client


# ── Simulated slow "database" ─────────────────────────────────
DB_CALL_COUNT = 0

def fetch_product_from_db(product_id: int) -> dict:
    global DB_CALL_COUNT
    DB_CALL_COUNT += 1
    time.sleep(0.05)    # simulate 50ms DB latency
    return {"id": product_id, "name": f"Product {product_id}", "price": product_id * 9.99}


# ── Cache decorator ───────────────────────────────────────────
def cache(ttl: int = 60):
    """
    Decorator that caches a route handler's JSON response in Redis.

    Usage:
        @app.get("/products/{product_id}")
        @cache(ttl=300)
        def get_product(product_id: int, redis=Depends(get_redis)):
            ...

    How it works:
      1. Build cache key from function name + arguments
      2. Try to get cached value from Redis
      3. On MISS: call the original function, cache the result
      4. On HIT: deserialize and return immediately
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, redis=Depends(get_redis), **kwargs):
            # Build a cache key from function name + all args
            key_parts = [func.__name__] + [str(a) for a in args] + [f"{k}={v}" for k, v in sorted(kwargs.items())]
            cache_key = ":".join(key_parts)

            # Check cache first
            cached = redis.get(cache_key)
            if cached is not None:
                print(f"  CACHE HIT  [{cache_key}]")
                return json.loads(cached)

            # Cache miss — call the real function
            print(f"  CACHE MISS [{cache_key}] — calling function")
            result = func(*args, **kwargs)

            # Store in cache with TTL
            redis.set(cache_key, json.dumps(result), ex=ttl)
            return result

        return wrapper
    return decorator


# ── Routes ────────────────────────────────────────────────────
@app.get("/products/{product_id}")
@cache(ttl=60)
def get_product(product_id: int, redis=Depends(get_redis)) -> dict:
    return fetch_product_from_db(product_id)


@app.delete("/cache")
def clear_cache(redis=Depends(get_redis)) -> dict:
    redis.flushdb()
    return {"message": "Cache cleared"}


# ── Tests ─────────────────────────────────────────────────────
if __name__ == "__main__":
    client = TestClient(app)

    print("=== Test: Cache miss → DB call ===")
    DB_CALL_COUNT = 0
    r1 = client.get("/products/1")
    assert r1.status_code == 200
    assert r1.json()["name"] == "Product 1"
    assert DB_CALL_COUNT == 1, "First call should hit DB"

    print("\n=== Test: Cache hit → no DB call ===")
    r2 = client.get("/products/1")
    assert r2.json() == r1.json()           # same data
    assert DB_CALL_COUNT == 1, "Second call should use cache"

    print("\n=== Test: Different product = different cache entry ===")
    r3 = client.get("/products/2")
    assert r3.json()["id"] == 2
    assert DB_CALL_COUNT == 2, "Different product = cache miss"

    print("\n=== Test: Clear cache → next call hits DB again ===")
    client.delete("/cache")
    r4 = client.get("/products/1")
    assert r4.json()["name"] == "Product 1"
    assert DB_CALL_COUNT == 3, "After clear, should hit DB again"

    print(f"\nAll cache assertions passed! Total DB calls: {DB_CALL_COUNT}")
    print("Expected: 3 (initial call, after clear, product 2)")
