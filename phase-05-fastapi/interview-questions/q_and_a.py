"""
Phase 5 — FastAPI Interview Questions & Answers
Run this file: python q_and_a.py

Q1. How does FastAPI's dependency injection differ from Express middleware?
Q2. What is Pydantic and why does FastAPI use it?
Q3. What is the difference between `def` and `async def` route handlers?
Q4. How does FastAPI auto-generate OpenAPI documentation?
Q5. When would you choose Flask over FastAPI?
"""

# ─────────────────────────────────────────────────────────────
# Q1. How does FastAPI's dependency injection differ from
#     Express middleware?
# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q1: FastAPI DI vs Express Middleware")
print("=" * 60)

Q1 = """
Express middleware:
  - Runs for ALL routes by default (unless you scope it)
  - Passes data through the request object: req.user = ...
  - Order-sensitive: must be registered before the route
  - Hard to test in isolation (needs full request lifecycle)

FastAPI Dependencies (Depends):
  - Per-route opt-in: only runs when declared
  - Returns a value directly into the route function signature
  - Composable: deps can depend on other deps (chaining)
  - Testable: override with app.dependency_overrides in tests

Express:
    const authMiddleware = (req, res, next) => {
      req.user = verifyToken(req.headers.authorization);
      next();
    };
    app.get('/me', authMiddleware, (req, res) => {
      res.json(req.user);
    });

FastAPI:
    def get_current_user(token: str = Depends(oauth2_scheme)):
        return verify_token(token)

    @app.get("/me")
    def me(user = Depends(get_current_user)):
        return user

Key advantage: FastAPI deps are composable and testable.
You can chain them (require_admin → get_current_user → get_db)
and override them in tests without monkey-patching.
"""
print(Q1)

# Runnable demo
from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient

app1 = FastAPI()

def get_value() -> int:
    return 42

def get_doubled(val: int = Depends(get_value)) -> int:
    return val * 2

@app1.get("/demo")
def demo(result: int = Depends(get_doubled)) -> dict:
    return {"result": result}

c1 = TestClient(app1)
assert c1.get("/demo").json() == {"result": 84}
print("  Demo: Depends chain 42 → 84 ✓\n")


# ─────────────────────────────────────────────────────────────
# Q2. What is Pydantic and why does FastAPI use it?
# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q2: Pydantic")
print("=" * 60)

Q2 = """
Pydantic is a data validation library that uses Python type hints
to parse and validate data at runtime.

FastAPI uses Pydantic for:
  1. Request body validation — invalid data → 422 automatically
  2. Response serialization — .model_dump() on the return value
  3. OpenAPI schema generation — Pydantic models become JSON schema
  4. Settings management (pydantic-settings)

JS comparison:
  - Like Zod + TypeScript but enforced at runtime
  - No manual .parse() needed — FastAPI calls it for you

Model separation pattern:
  UserCreate  (request)  → has password
  UserOut     (response) → no password
  UserInDB    (internal) → has hashed_password
  — never accidentally leak the wrong fields —
"""
print(Q2)

from pydantic import BaseModel, Field, field_validator

class CreateRequest(BaseModel):
    name: str = Field(..., min_length=1)
    age: int = Field(..., ge=0, le=150)

    @field_validator("name")
    @classmethod
    def name_must_be_title(cls, v: str) -> str:
        return v.strip().title()

try:
    m = CreateRequest(name="  alice  ", age=25)
    assert m.name == "Alice"   # stripped & title-cased
    assert m.age  == 25
    print("  Pydantic auto-coerces & validates ✓")
except Exception as e:
    print(f"  ERROR: {e}")

try:
    CreateRequest(name="", age=25)
    print("  ERROR: should have raised")
except Exception:
    print("  Empty name → ValidationError caught ✓\n")


# ─────────────────────────────────────────────────────────────
# Q3. def vs async def route handlers
# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q3: def vs async def route handlers")
print("=" * 60)

Q3 = """
FastAPI supports both sync (def) and async (async def) handlers.

async def — runs on the event loop directly:
  - Use when calling async I/O: `await db.fetch()`, `await httpx.get()`
  - Does NOT block the event loop
  - If you accidentally call blocking code (time.sleep, requests.get),
    you WILL block the event loop and kill performance

def — runs in a thread pool automatically:
  - FastAPI calls it in `anyio.to_thread.run_sync()` for you
  - Safe for blocking I/O (SQLite, sync libraries, file reads)
  - Slightly more overhead (thread spawn), but correct

Rule of thumb:
  - Using async libraries (httpx, asyncpg, motor) → async def
  - Using sync libraries (psycopg2, requests, file I/O) → def
  - If unsure → def (FastAPI handles the thread)

Gotcha (Node.js habit):
  In Node, everything is async. In Python, the default is SYNC.
  You must explicitly write async def and use await.
"""
print(Q3)

import asyncio
import time

app2 = FastAPI()

@app2.get("/sync")
def sync_route() -> dict:
    time.sleep(0.001)   # blocking — FastAPI runs in thread pool
    return {"mode": "sync"}

@app2.get("/async")
async def async_route() -> dict:
    await asyncio.sleep(0.001)   # non-blocking — runs on event loop
    return {"mode": "async"}

c2 = TestClient(app2)
assert c2.get("/sync").json()["mode"]  == "sync"
assert c2.get("/async").json()["mode"] == "async"
print("  Both def and async def work correctly ✓\n")


# ─────────────────────────────────────────────────────────────
# Q4. How does FastAPI auto-generate OpenAPI documentation?
# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q4: Auto-generated OpenAPI docs")
print("=" * 60)

Q4 = """
FastAPI generates OpenAPI (formerly Swagger) JSON at /openapi.json
and serves interactive docs at /docs (Swagger UI) and /redoc.

The schema is built from:
  1. Route decorators — @app.get("/items/{id}") → path + method
  2. Python type hints — path params, query params detected automatically
  3. Pydantic models — request bodies and response shapes become JSON schema
  4. Field() metadata — min_length, ge, description → validation docs
  5. response_model — what the endpoint returns
  6. status_code — documented in the schema
  7. tags, summary, description from the route decorator or docstring

Example: this route auto-documents everything:
    @app.get(
        "/items/{item_id}",
        response_model=ItemOut,
        status_code=200,
        tags=["items"],
        summary="Get a single item",
    )
    def get_item(
        item_id: int = Path(..., ge=1),
        search: str | None = Query(None, max_length=50),
    ) -> ItemOut: ...

In Express you'd need swagger-jsdoc + swagger-ui-express + manual annotations.
FastAPI generates this for FREE from your existing type hints.
"""
print(Q4)

from pydantic import BaseModel as BM

class Item(BM):
    id: int
    name: str

app3 = FastAPI()

@app3.get("/items/{item_id}", response_model=Item, tags=["items"])
def get_item(item_id: int) -> Item:
    """Fetch a single item by ID."""
    return Item(id=item_id, name=f"Item {item_id}")

c3 = TestClient(app3)
schema = c3.get("/openapi.json").json()
assert "items" in str(schema)
assert "/items/{item_id}" in schema["paths"]
print("  /openapi.json includes the route and schema ✓\n")


# ─────────────────────────────────────────────────────────────
# Q5. When would you choose Flask over FastAPI?
# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q5: Flask vs FastAPI — when to pick which")
print("=" * 60)

Q5 = """
FastAPI (choose by default for new projects):
  ✅ Building REST APIs with validation
  ✅ Need auto-generated OpenAPI docs
  ✅ Using async libraries (asyncpg, httpx, motor)
  ✅ Want type safety and IDE support
  ✅ Building data science / ML APIs (validated inputs matter)

Flask (choose when):
  ⚡ Maintaining an existing Flask codebase
  ⚡ The team already knows Flask deeply
  ⚡ Simple static site or template-rendered pages (Flask has better Jinja2 integration)
  ⚡ Using extensions only available for Flask (Flask-Admin, Flask-SQLAlchemy old apps)
  ⚡ Project is so small that even FastAPI's minimal overhead matters

Key differences:
  | Feature          | Flask          | FastAPI          |
  |------------------|----------------|------------------|
  | Async default    | No (but ASGI via quart) | Yes         |
  | Validation       | Manual (marshmallow/WTForms) | Pydantic auto |
  | OpenAPI docs     | Separate extension | Built-in     |
  | Performance      | Moderate (WSGI) | High (ASGI)   |
  | Maturity         | 2010 — very stable | 2018 — modern |
  | Learning curve   | Lower          | Slightly higher  |

For AI Engineering work → always FastAPI.
You need async (LLM API calls), validation (Pydantic models match
LLM structured output), and streaming (SSE responses).
"""
print(Q5)

print("─" * 60)
print("All 5 Q&As complete. Key takeaways:")
print("  1. Depends() > Express middleware: composable, testable")
print("  2. Pydantic = runtime Zod: auto-validates + auto-docs")
print("  3. def routes run in thread pool; async def on event loop")
print("  4. OpenAPI docs are FREE — generated from type hints")
print("  5. New projects → FastAPI; legacy / templates → Flask")
