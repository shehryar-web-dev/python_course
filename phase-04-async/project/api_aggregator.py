# ============================================================
# PHASE 4 PROJECT — Async API Aggregator
# ============================================================
# Fetches data from multiple public APIs concurrently,
# merges results, and writes a JSON report.
#
# APIs used (all free, no auth required):
#   - httpbin.org  — HTTP testing
#   - jsonplaceholder.typicode.com — fake REST API
#   - catfact.ninja — random cat facts
#   - dog.ceo — random dog images
#   - numbersapi.com — facts about numbers
#
# Install: uv add httpx
# Run:     python api_aggregator.py
# ============================================================
import asyncio
import json
import time
import httpx


# ── Individual fetchers ──────────────────────────────────────

async def fetch_user(client: httpx.AsyncClient, user_id: int) -> dict:
    """Fetch a user from JSONPlaceholder."""
    response = await client.get(
        f"https://jsonplaceholder.typicode.com/users/{user_id}",
        timeout=10.0,
    )
    response.raise_for_status()
    data = response.json()
    return {
        "id": data["id"],
        "name": data["name"],
        "email": data["email"],
        "city": data["address"]["city"],
        "company": data["company"]["name"],
    }

async def fetch_posts_for_user(client: httpx.AsyncClient, user_id: int) -> list[dict]:
    """Fetch posts for a specific user."""
    response = await client.get(
        "https://jsonplaceholder.typicode.com/posts",
        params={"userId": user_id},
        timeout=10.0,
    )
    response.raise_for_status()
    posts = response.json()
    return [{"id": p["id"], "title": p["title"][:50]} for p in posts[:3]]

async def fetch_cat_fact(client: httpx.AsyncClient) -> str:
    """Fetch a random cat fact."""
    try:
        response = await client.get("https://catfact.ninja/fact", timeout=5.0)
        response.raise_for_status()
        return response.json()["fact"]
    except (httpx.RequestError, httpx.HTTPStatusError):
        return "Cat fact unavailable"

async def fetch_dog_image(client: httpx.AsyncClient) -> str:
    """Fetch a random dog image URL."""
    try:
        response = await client.get("https://dog.ceo/api/breeds/image/random", timeout=5.0)
        response.raise_for_status()
        return response.json()["message"]
    except (httpx.RequestError, httpx.HTTPStatusError):
        return "Dog image unavailable"

async def fetch_number_fact(client: httpx.AsyncClient, number: int) -> str:
    """Fetch a fact about a number."""
    try:
        response = await client.get(
            f"http://numbersapi.com/{number}",
            timeout=5.0,
            headers={"Accept": "application/json"},
        )
        return response.text
    except (httpx.RequestError, httpx.HTTPStatusError):
        return f"No fact available for {number}"


# ── User profile builder (concurrent sub-fetches) ────────────

async def build_user_profile(
    client: httpx.AsyncClient,
    user_id: int,
    semaphore: asyncio.Semaphore,
) -> dict:
    """Fetch a user + their posts concurrently, under a semaphore."""
    async with semaphore:
        user, posts = await asyncio.gather(
            fetch_user(client, user_id),
            fetch_posts_for_user(client, user_id),
        )
        return {**user, "recent_posts": posts}


# ── Main aggregator ──────────────────────────────────────────

async def aggregate() -> dict:
    """
    Fetch from all sources concurrently and build a report.
    Demonstrates: gather, semaphore, error handling, timing.
    """
    print("Starting async API aggregation...")
    start = time.perf_counter()

    async with httpx.AsyncClient() as client:
        semaphore = asyncio.Semaphore(3)   # max 3 concurrent user fetches

        # Fire everything concurrently:
        (
            users_result,
            cat_fact,
            dog_image,
            number_fact,
        ) = await asyncio.gather(
            # Fetch 5 users concurrently (rate-limited to 3 at a time):
            asyncio.gather(
                *[build_user_profile(client, uid, semaphore) for uid in range(1, 6)]
            ),
            fetch_cat_fact(client),
            fetch_dog_image(client),
            fetch_number_fact(client, 42),
            return_exceptions=True,   # don't let one failure kill everything
        )

    elapsed = time.perf_counter() - start

    # Handle any exceptions from return_exceptions=True
    def safe(value: object, fallback: object) -> object:
        return fallback if isinstance(value, Exception) else value

    report = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "fetch_duration_seconds": round(elapsed, 3),
        "users": safe(users_result, []),
        "fun_facts": {
            "cat": safe(cat_fact, "unavailable"),
            "dog_image": safe(dog_image, "unavailable"),
            "number_42": safe(number_fact, "unavailable"),
        },
        "stats": {
            "total_users": len(safe(users_result, [])),
            "total_posts": sum(
                len(u.get("recent_posts", []))
                for u in (safe(users_result, []) or [])
                if isinstance(u, dict)
            ),
        },
    }

    print(f"Done in {elapsed:.2f}s")
    return report


# ── Sequential baseline (for comparison) ─────────────────────

async def aggregate_sequential() -> float:
    """Same work done sequentially — for timing comparison."""
    start = time.perf_counter()
    async with httpx.AsyncClient() as client:
        for uid in range(1, 4):   # only 3 users for brevity
            await fetch_user(client, uid)
            await fetch_posts_for_user(client, uid)
        await fetch_cat_fact(client)
        await fetch_dog_image(client)
    return time.perf_counter() - start


async def main():
    # Run concurrent version
    report = await aggregate()

    # Save report
    with open("api_report.json", "w") as f:
        json.dump(report, f, indent=2)

    print(f"\nReport saved to api_report.json")
    print(f"Users fetched: {report['stats']['total_users']}")
    print(f"Posts fetched: {report['stats']['total_posts']}")
    print(f"Cat fact: {report['fun_facts']['cat'][:80]}...")

    # Compare with sequential
    print("\nRunning sequential version for comparison (first 3 users)...")
    sequential_time = await aggregate_sequential()
    print(f"Sequential: {sequential_time:.2f}s")
    print(f"Concurrent: {report['fetch_duration_seconds']}s")
    print(f"Speedup: {sequential_time / report['fetch_duration_seconds']:.1f}x")


if __name__ == "__main__":
    asyncio.run(main())
