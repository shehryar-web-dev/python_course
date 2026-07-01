# ============================================================
# PHASE 5 — LESSON 3: Dependency Injection
# ============================================================
# Dependency injection is FastAPI's most powerful feature.
# It's more composable than Express middleware.
#
# JS comparison:
# - Express: middleware runs for every request in order
# - FastAPI: dependencies are declared per-route, injected by FastAPI,
#   composable (deps can have their own deps), and testable
#
# Run: uvicorn 03_dependency_injection:app --reload
# ============================================================
from fastapi import FastAPI, Depends, HTTPException, Header, Query, status

app = FastAPI()


# ══════════════════════════════════════════════════════════════
# 1. BASIC DEPENDENCY — a function that returns a value
# ══════════════════════════════════════════════════════════════

def get_current_time() -> str:
    from datetime import datetime
    return datetime.utcnow().isoformat()

# FastAPI calls get_current_time() and injects the result:
@app.get("/time")
def get_time(current_time: str = Depends(get_current_time)):
    return {"time": current_time}


# ── Pagination dependency — use across many routes ────────────
# JS equivalent: middleware that reads req.query.page and attaches to req

class Pagination:
    def __init__(self, page: int = Query(1, ge=1), limit: int = Query(20, ge=1, le=100)):
        self.page = page
        self.limit = limit
        self.offset = (page - 1) * limit

def get_pagination(pagination: Pagination = Depends()) -> Pagination:
    return pagination

@app.get("/users")
def list_users(pagination: Pagination = Depends(get_pagination)):
    return {
        "page": pagination.page,
        "limit": pagination.limit,
        "offset": pagination.offset,
        "users": [{"id": i} for i in range(pagination.offset, pagination.offset + pagination.limit)],
    }

@app.get("/products")
def list_products(pagination: Pagination = Depends(get_pagination)):
    # Same pagination logic reused — no copy-paste
    return {"page": pagination.page, "products": []}


# ══════════════════════════════════════════════════════════════
# 2. AUTHENTICATION DEPENDENCY — the most common pattern
# ══════════════════════════════════════════════════════════════

FAKE_DB = {
    "user-token-alice": {"id": 1, "name": "Alice", "role": "admin"},
    "user-token-bob":   {"id": 2, "name": "Bob",   "role": "viewer"},
}

def get_current_user(authorization: str = Header(..., alias="Authorization")) -> dict:
    """Extract and validate bearer token from Authorization header.

    Raises 401 if token is missing or invalid.
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header must be 'Bearer <token>'",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = authorization.removeprefix("Bearer ")
    user = FAKE_DB.get(token)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

@app.get("/me")
def get_me(current_user: dict = Depends(get_current_user)):
    return current_user   # only reachable with valid token


# ══════════════════════════════════════════════════════════════
# 3. CHAINING DEPENDENCIES — deps can have their own deps
# ══════════════════════════════════════════════════════════════

def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    """Depends on get_current_user. Adds role check on top."""
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required",
        )
    return current_user

@app.delete("/users/{user_id}")
def admin_delete_user(
    user_id: int,
    admin: dict = Depends(require_admin),   # chains: header → auth → role check
):
    return {"deleted": user_id, "by": admin["name"]}

# The dependency chain runs automatically:
# request → get_current_user (reads header, validates token)
#         → require_admin (checks role)
#         → route handler (does the actual work)


# ══════════════════════════════════════════════════════════════
# 4. GENERATOR DEPENDENCIES — setup + teardown (yield)
# ══════════════════════════════════════════════════════════════
# This is the pattern for database sessions.
# JS equivalent: middleware that opens/closes a DB connection per request.

import sqlite3
import tempfile
import os

def get_db():
    """Provide a DB connection per request, always close it after."""
    db_path = tempfile.mktemp(suffix=".db")
    conn = sqlite3.connect(db_path)
    conn.execute("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, name TEXT)")
    conn.commit()
    try:
        yield conn            # route handler runs here, receives conn
    finally:
        conn.close()          # ALWAYS runs — even if route raises an exception
        os.remove(db_path)

@app.get("/items")
def list_items(db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute("SELECT id, name FROM items").fetchall()
    return [{"id": r[0], "name": r[1]} for r in rows]

@app.post("/items")
def create_item(name: str, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.execute("INSERT INTO items (name) VALUES (?)", (name,))
    db.commit()
    return {"id": cursor.lastrowid, "name": name}


# ══════════════════════════════════════════════════════════════
# 5. CACHING DEPENDENCIES — use_cache (default True)
# ══════════════════════════════════════════════════════════════
# By default, if a dependency is requested multiple times in the
# SAME request, FastAPI calls it ONCE and reuses the result.

call_count = 0

def get_settings():
    global call_count
    call_count += 1
    print(f"  get_settings called (count: {call_count})")
    return {"debug": True, "version": "1.0.0"}

# Two dependencies both use get_settings — called ONCE per request:
def dep_a(settings: dict = Depends(get_settings)) -> str:
    return f"A: debug={settings['debug']}"

def dep_b(settings: dict = Depends(get_settings)) -> str:
    return f"B: version={settings['version']}"

@app.get("/cached-deps")
def cached(a: str = Depends(dep_a), b: str = Depends(dep_b)):
    return {"a": a, "b": b}   # get_settings only called once


# To disable caching (call dep fresh each time):
# settings: dict = Depends(get_settings, use_cache=False)


# ══════════════════════════════════════════════════════════════
# 6. CLASS-BASED DEPENDENCIES
# ══════════════════════════════════════════════════════════════
# When a dependency needs configuration, make it a class.
# The class instance is the dependency factory.

class RateLimiter:
    def __init__(self, max_calls: int, window_seconds: int = 60):
        self.max_calls = max_calls
        self.window_seconds = window_seconds
        self._counts: dict[str, list[float]] = {}

    def __call__(self, client_ip: str = Header("127.0.0.1", alias="X-Forwarded-For")) -> None:
        import time
        now = time.time()
        window_start = now - self.window_seconds

        calls = self._counts.get(client_ip, [])
        calls = [t for t in calls if t > window_start]   # keep only recent
        calls.append(now)
        self._counts[client_ip] = calls

        if len(calls) > self.max_calls:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded: {self.max_calls} calls per {self.window_seconds}s",
                headers={"Retry-After": str(self.window_seconds)},
            )

# Instantiate with config — the instance IS the dependency:
strict_limit = RateLimiter(max_calls=10, window_seconds=60)
loose_limit  = RateLimiter(max_calls=100, window_seconds=60)

@app.get("/api/expensive", dependencies=[Depends(strict_limit)])
def expensive_operation():
    return {"result": "expensive data"}

@app.get("/api/cheap", dependencies=[Depends(loose_limit)])
def cheap_operation():
    return {"result": "cheap data"}


# ══════════════════════════════════════════════════════════════
# 7. GLOBAL DEPENDENCIES — apply to ALL routes
# ══════════════════════════════════════════════════════════════

def log_request(request: "Request") -> None:
    print(f"  → {request.method} {request.url.path}")

# Applied in router or app:
# app = FastAPI(dependencies=[Depends(log_request)])
# router = APIRouter(dependencies=[Depends(require_admin)])

from fastapi import Request

@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    print(f"  → {request.method} {request.url}")
    response = await call_next(request)
    print(f"  ← {response.status_code}")
    return response


# ══════════════════════════════════════════════════════════════
# SUMMARY: WHY DEPS > EXPRESS MIDDLEWARE
# ══════════════════════════════════════════════════════════════
"""
Express middleware:
  - Runs for ALL routes (or manually scoped with router.use())
  - Attaches to req object (req.user, req.db)
  - Hard to test in isolation
  - Order-dependent

FastAPI dependencies:
  - Declared per-route — explicit, no hidden globals
  - Return values, not mutations — no req.user hack
  - Trivially testable: just call the dep function directly
  - Composable — dep_a can depend on dep_b which depends on dep_c
  - Cached per request by default
  - Generator deps handle cleanup (yield pattern)
"""
