# ============================================================
# PHASE 4 — LESSON 4: HTTP Requests with httpx
# ============================================================
# httpx is Python's modern HTTP client.
# JS equivalent: fetch / axios — but for both sync AND async.
#
# Install: uv add httpx
#
# Why httpx over requests?
# - requests: sync only — blocks the event loop in async code
# - aiohttp: async only — different API from sync
# - httpx: BOTH sync and async with the SAME API
#   Also adds: HTTP/2, timeouts by default, type hints
# ============================================================
import asyncio
import httpx
import time


# ── 1. SYNC USAGE (like requests) ───────────────────────────
# Use when you're NOT in async code (scripts, CLI tools)

def sync_examples():
    # GET request
    with httpx.Client(timeout=10.0) as client:
        response = client.get("https://httpbin.org/json")

    print(f"Status: {response.status_code}")
    print(f"Headers: {dict(response.headers)}")
    print(f"JSON: {response.json()}")
    print(f"Text: {response.text[:100]}")

    # POST with JSON body
    with httpx.Client() as client:
        response = client.post(
            "https://httpbin.org/post",
            json={"name": "Alice", "age": 30}   # auto-sets Content-Type: application/json
        )
        print(f"Posted: {response.json()['json']}")

    # Query parameters
    with httpx.Client() as client:
        response = client.get(
            "https://httpbin.org/get",
            params={"search": "python", "page": 1, "limit": 10}
            # URL becomes: /get?search=python&page=1&limit=10
        )
        print(f"Params received: {response.json()['args']}")

    # Headers and auth
    with httpx.Client() as client:
        response = client.get(
            "https://httpbin.org/headers",
            headers={"Authorization": "Bearer my-token", "X-Custom": "value"}
        )
        print(f"Headers received: {response.json()['headers']}")


# ── 2. ASYNC USAGE — what you'll use with FastAPI / asyncio ──

async def async_get(url: str, client: httpx.AsyncClient) -> dict:
    """Single async GET request."""
    response = await client.get(url)
    response.raise_for_status()   # raises httpx.HTTPStatusError on 4xx/5xx
    return response.json()

async def async_examples():
    # AsyncClient — the async equivalent of httpx.Client
    # Use a SINGLE client instance for connection pooling (like axios instance)
    async with httpx.AsyncClient(
        timeout=httpx.Timeout(10.0, connect=5.0),
        headers={"User-Agent": "MyApp/1.0"},
    ) as client:

        # Single request
        data = await async_get("https://httpbin.org/json", client)
        print(f"Async GET: {data['slideshow']['title']}")

        # Concurrent requests — same URL, different params (like Promise.all)
        start = time.perf_counter()
        results = await asyncio.gather(
            client.get("https://httpbin.org/delay/0.2"),
            client.get("https://httpbin.org/delay/0.2"),
            client.get("https://httpbin.org/delay/0.2"),
        )
        elapsed = time.perf_counter() - start
        statuses = [r.status_code for r in results]
        print(f"3 concurrent requests: {statuses} in {elapsed:.2f}s (not 0.6s!)")

        # POST with error handling
        try:
            response = await client.post(
                "https://httpbin.org/post",
                json={"message": "hello async"},
            )
            response.raise_for_status()
            print(f"POST response: {response.json()['json']}")
        except httpx.HTTPStatusError as e:
            print(f"HTTP error {e.response.status_code}: {e}")
        except httpx.RequestError as e:
            print(f"Network error: {e}")   # timeout, connection refused, etc.

asyncio.run(async_examples())


# ── 3. REAL PATTERN: API CLIENT CLASS ────────────────────────
# Build a reusable async API client — this is the pattern used
# in real applications and FastAPI services.

class GitHubClient:
    """Async GitHub API client — reusable across multiple requests."""

    BASE_URL = "https://api.github.com"

    def __init__(self, token: str | None = None) -> None:
        headers = {"Accept": "application/vnd.github.v3+json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"

        self._client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            headers=headers,
            timeout=httpx.Timeout(15.0),
        )

    async def __aenter__(self) -> "GitHubClient":
        return self

    async def __aexit__(self, *args: object) -> None:
        await self._client.aclose()

    async def get_user(self, username: str) -> dict:
        response = await self._client.get(f"/users/{username}")
        response.raise_for_status()
        return response.json()

    async def get_repos(self, username: str, per_page: int = 5) -> list[dict]:
        response = await self._client.get(
            f"/users/{username}/repos",
            params={"per_page": per_page, "sort": "updated"},
        )
        response.raise_for_status()
        return response.json()

    async def get_user_with_repos(self, username: str) -> dict:
        """Fetch user and their repos concurrently."""
        user, repos = await asyncio.gather(
            self.get_user(username),
            self.get_repos(username, per_page=3),
        )
        return {
            "user": user["login"],
            "followers": user["followers"],
            "repos": [{"name": r["name"], "stars": r["stargazers_count"]} for r in repos],
        }


async def demo_github_client():
    async with GitHubClient() as gh:
        # Fetch multiple users concurrently
        users = await asyncio.gather(
            gh.get_user("torvalds"),
            gh.get_user("gvanrossum"),   # Python's creator
        )
        for user in users:
            print(f"{user['login']}: {user.get('followers', 0)} followers")

# asyncio.run(demo_github_client())   # uncomment to run (hits real GitHub API)


# ── 4. STREAMING RESPONSES ───────────────────────────────────
# For large responses — process chunks without loading all into memory.
# Critical for AI API streaming responses (Claude, GPT).

async def stream_response(url: str):
    async with httpx.AsyncClient() as client:
        async with client.stream("GET", url) as response:
            async for chunk in response.aiter_text(chunk_size=100):
                print(f"  Chunk ({len(chunk)} chars): {chunk[:50]}...")

# asyncio.run(stream_response("https://httpbin.org/stream/3"))


# ── 5. RETRY WITH HTTPX ──────────────────────────────────────
# httpx doesn't auto-retry — implement it with your decorator from Phase 2:

async def get_with_retry(
    client: httpx.AsyncClient,
    url: str,
    retries: int = 3,
    delay: float = 1.0,
) -> httpx.Response:
    for attempt in range(1, retries + 1):
        try:
            response = await client.get(url)
            response.raise_for_status()
            return response
        except (httpx.HTTPStatusError, httpx.RequestError) as e:
            if attempt == retries:
                raise
            print(f"Attempt {attempt} failed: {e}. Retrying in {delay}s...")
            await asyncio.sleep(delay)
    raise RuntimeError("unreachable")


# ── 6. COMMON HTTPX EXCEPTIONS ───────────────────────────────
print("""
EXCEPTION                    | WHEN
─────────────────────────────────────────────────────
httpx.RequestError           | Network problem (timeout, DNS, etc)
httpx.TimeoutException       | Request exceeded timeout
httpx.ConnectError           | Can't connect to server
httpx.HTTPStatusError        | 4xx or 5xx response (must call raise_for_status())
httpx.TooManyRedirects       | Too many redirects
""")

# response.raise_for_status() — like fetch() + if (!res.ok) throw new Error()
# Without it, httpx does NOT raise on 404/500 — you must call it explicitly.
