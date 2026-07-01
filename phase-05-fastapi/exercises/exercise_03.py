"""
Exercise 03 — Request/Response Logging Middleware

Goal: Build a middleware that logs method, path, status, and duration.

Express equivalent using morgan:
    app.use(morgan(':method :url :status :response-time ms'))

FastAPI middleware using @app.middleware("http"):
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        ...

Key difference:
- Express middleware calls next() synchronously
- FastAPI middleware uses `await call_next(request)` — async

Run:  uvicorn exercise_03:app --reload
      Then hit http://localhost:8000/ to see log output.
"""
import logging
import time

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("api")

app = FastAPI(title="Logging Middleware Exercise")


# ── Middleware ────────────────────────────────────────────────
@app.middleware("http")
async def log_requests(request: Request, call_next) -> Response:
    """
    Log every request: method path  status  duration_ms

    call_next is like Express's `next` but async:
      Express:  next()
      FastAPI:  await call_next(request)
    """
    start = time.perf_counter()

    try:
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000

        logger.info(
            "%-7s %-30s %3d  %.1fms",
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
        )
        return response

    except Exception as exc:
        duration_ms = (time.perf_counter() - start) * 1000
        logger.error(
            "%-7s %-30s ERR  %.1fms  %s",
            request.method,
            request.url.path,
            duration_ms,
            exc,
        )
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})


# ── Optional: add response headers for observability ─────────
@app.middleware("http")
async def add_process_time_header(request: Request, call_next) -> Response:
    """Add X-Process-Time header to every response — useful for clients."""
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Process-Time"] = f"{(time.perf_counter() - start) * 1000:.2f}ms"
    return response


# ── Routes ────────────────────────────────────────────────────
@app.get("/")
def root():
    return {"message": "Hello from the logged API!"}


@app.get("/slow")
async def slow_endpoint():
    import asyncio
    await asyncio.sleep(0.1)
    return {"message": "That took a moment"}


@app.get("/error")
def error_endpoint():
    raise ValueError("Something went wrong!")


@app.get("/items/{item_id}")
def get_item(item_id: int):
    return {"id": item_id, "name": f"Item {item_id}"}


# ── Assertions ────────────────────────────────────────────────
if __name__ == "__main__":
    from fastapi.testclient import TestClient
    client = TestClient(app, raise_server_exceptions=False)

    # Normal request — check header added
    r = client.get("/")
    assert r.status_code == 200
    assert "X-Process-Time" in r.headers
    assert r.headers["X-Process-Time"].endswith("ms")

    # Item route
    r = client.get("/items/42")
    assert r.status_code == 200
    assert r.json()["id"] == 42

    # Error route — middleware should catch and return 500
    r = client.get("/error")
    assert r.status_code == 500

    print("All middleware assertions passed!")
    print("Start the server with 'uvicorn exercise_03:app --reload' and watch the logs!")
