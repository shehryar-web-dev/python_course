# ============================================================
# PHASE 5 — LESSON 1: FastAPI Introduction
# ============================================================
# Install: uv add fastapi uvicorn[standard]
# Run:     uvicorn 01_fastapi_intro:app --reload
# Docs:    http://localhost:8000/docs  (auto-generated Swagger UI!)
#
# JS/Express comparison at every step.
# ============================================================
from fastapi import FastAPI, Path, Query, Body, HTTPException, status
from pydantic import BaseModel

# ── Creating the app ─────────────────────────────────────────
# JS:  const app = express();
# PY:  app = FastAPI()

app = FastAPI(
    title="Phase 5 Learning API",
    description="FastAPI intro for Node.js developers",
    version="0.1.0",
)


# ══════════════════════════════════════════════════════════════
# 1. BASIC ROUTING — @decorator instead of app.get()
# ══════════════════════════════════════════════════════════════

# JS Express:
#   app.get('/', (req, res) => res.json({ message: 'Hello' }))
#
# FastAPI:
#   @app.get("/")
#   def root(): return {"message": "Hello"}
#
# KEY DIFFERENCE: Return a dict/Pydantic model — FastAPI auto-serializes to JSON.
# No res.json() needed. No res.send(). Just return the data.

@app.get("/")
def root():
    return {"message": "Hello from FastAPI!", "docs": "/docs"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


# ── async def vs def ─────────────────────────────────────────
# Both work. FastAPI handles both correctly.
# Use async def when: calling await inside (DB, HTTP calls, etc.)
# Use def when:       CPU-bound or calling sync-only libraries.

@app.get("/async-example")
async def async_route():
    import asyncio
    await asyncio.sleep(0)   # would be: await db.query(...)
    return {"message": "I'm async"}


# ══════════════════════════════════════════════════════════════
# 2. PATH PARAMETERS
# ══════════════════════════════════════════════════════════════

# JS Express:   app.get('/users/:id', (req, res) => req.params.id)
# FastAPI:      @app.get('/users/{user_id}')  + def fn(user_id: int)

@app.get("/users/{user_id}")
def get_user(user_id: int):                # type hint → auto-validates!
    # If user_id can't be converted to int → 422 Unprocessable Entity (auto)
    # No parseInt(), no isNaN() checks needed.
    if user_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found",
        )
    return {"user_id": user_id, "name": f"User #{user_id}"}


# Path with string param + validation using Path()
@app.get("/items/{item_slug}")
def get_item(
    item_slug: str = Path(
        ...,                        # ... = required (no default)
        min_length=3,
        max_length=50,
        pattern=r"^[a-z0-9-]+$",   # only lowercase, digits, hyphens
        description="URL-friendly item identifier",
        examples=["my-item-123"],
    )
):
    return {"slug": item_slug}


# IMPORTANT: Order matters — specific routes must come before parameterized ones
@app.get("/users/me")           # ← must be BEFORE /users/{user_id}
def get_current_user():
    return {"user_id": 1, "name": "Alice (current user)"}


# ══════════════════════════════════════════════════════════════
# 3. QUERY PARAMETERS
# ══════════════════════════════════════════════════════════════

# JS Express:   req.query.search, req.query.page
# FastAPI:      function parameters that aren't path params = query params

# GET /search?q=python&page=1&limit=20&active=true
@app.get("/search")
def search(
    q: str,                                         # required: ?q=...
    page: int = Query(default=1, ge=1),             # optional, must be >= 1
    limit: int = Query(default=20, ge=1, le=100),   # optional, 1-100
    active: bool = True,                            # optional bool: ?active=false
    tags: list[str] = Query(default=[]),            # ?tags=python&tags=fastapi
):
    return {
        "query": q,
        "page": page,
        "limit": limit,
        "active": active,
        "tags": tags,
        "results": [f"result for '{q}' page {page}"],
    }

# Bool query params: FastAPI accepts:
# true/false, True/False, 1/0, on/off, yes/no — all parsed correctly


# ══════════════════════════════════════════════════════════════
# 4. REQUEST BODY — Pydantic models (covered in detail in lesson 2)
# ══════════════════════════════════════════════════════════════

class CreateUserRequest(BaseModel):
    name: str
    email: str
    age: int = 0

# JS Express:   req.body.name  (needs express.json() middleware)
# FastAPI:      body: CreateUserRequest — auto-parsed and validated

@app.post("/users", status_code=status.HTTP_201_CREATED)
def create_user(body: CreateUserRequest):
    # body is already a validated Python object
    # body.name, body.email, body.age — fully typed
    return {
        "id": 999,           # would come from DB
        "name": body.name,
        "email": body.email,
        "age": body.age,
    }


# ══════════════════════════════════════════════════════════════
# 5. HTTP METHODS + STATUS CODES
# ══════════════════════════════════════════════════════════════

# FastAPI supports all HTTP methods:
# @app.get, @app.post, @app.put, @app.patch, @app.delete, @app.options

@app.put("/users/{user_id}")
def update_user(user_id: int, body: CreateUserRequest):
    return {"user_id": user_id, **body.model_dump()}

@app.patch("/users/{user_id}")
def partial_update(user_id: int, name: str = Body(None), email: str = Body(None)):
    updates = {k: v for k, v in {"name": name, "email": email}.items() if v is not None}
    return {"user_id": user_id, "updated_fields": updates}

@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int):
    # Return None for 204 No Content
    return None


# ══════════════════════════════════════════════════════════════
# 6. ERROR RESPONSES — HTTPException
# ══════════════════════════════════════════════════════════════

# JS Express:   res.status(404).json({ error: 'Not found' })
# FastAPI:      raise HTTPException(status_code=404, detail="Not found")

@app.get("/protected")
def protected_route(token: str = Query(...)):
    if token != "secret":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},   # custom headers
        )
    return {"secret": "data"}


# Custom exception handler — like Express error middleware
from fastapi import Request
from fastapi.responses import JSONResponse

class BusinessLogicError(Exception):
    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message

@app.exception_handler(BusinessLogicError)
async def business_error_handler(request: Request, exc: BusinessLogicError):
    return JSONResponse(
        status_code=422,
        content={"error_code": exc.code, "message": exc.message},
    )

@app.get("/demo-error")
def demo_error():
    raise BusinessLogicError("INSUFFICIENT_FUNDS", "Balance too low")


# ══════════════════════════════════════════════════════════════
# 7. RESPONSE MODEL — control what gets returned
# ══════════════════════════════════════════════════════════════

class UserInDB(BaseModel):
    id: int
    name: str
    email: str
    hashed_password: str    # we do NOT want this in API responses!

class UserOut(BaseModel):
    id: int
    name: str
    email: str
    # notice: no hashed_password

@app.get("/users/{user_id}/safe", response_model=UserOut)
def get_user_safe(user_id: int) -> UserInDB:
    # Returns UserInDB (has password), but FastAPI FILTERS to UserOut
    db_user = UserInDB(
        id=user_id,
        name="Alice",
        email="alice@example.com",
        hashed_password="$2b$bcrypt_hash_here",
    )
    return db_user  # password field is stripped by response_model


# ══════════════════════════════════════════════════════════════
# 8. BACKGROUND TASKS
# ══════════════════════════════════════════════════════════════
# Run work AFTER sending the response — like setImmediate() in Node.js

from fastapi import BackgroundTasks

def send_welcome_email(email: str, name: str):
    """Runs in the background after response is sent."""
    print(f"[background] Sending welcome email to {email}...")
    import time; time.sleep(0.5)   # simulate email sending
    print(f"[background] Email sent to {name}")

@app.post("/users/register")
def register(body: CreateUserRequest, background_tasks: BackgroundTasks):
    # 1. Create user in DB (sync, must complete before response)
    new_user = {"id": 1, **body.model_dump()}

    # 2. Schedule background work (runs AFTER response)
    background_tasks.add_task(send_welcome_email, body.email, body.name)

    # 3. Return immediately — email sends in background
    return new_user


# ══════════════════════════════════════════════════════════════
# FastAPI vs Express.js CHEATSHEET
# ══════════════════════════════════════════════════════════════
"""
FEATURE              | Express.js                        | FastAPI
─────────────────────────────────────────────────────────────────────
Route GET            | app.get('/', fn)                  | @app.get("/")
Route POST           | app.post('/', fn)                 | @app.post("/")
Path param           | req.params.id                     | def fn(id: int)
Query param          | req.query.page                    | def fn(page: int = 1)
Request body         | req.body.name (after middleware)  | body: MyModel
Send JSON            | res.json({ key: val })            | return {"key": val}
Status code          | res.status(201).json(...)         | status_code=201
Error response       | res.status(404).json({error:''}) | raise HTTPException(404)
Middleware           | app.use(fn)                       | @app.middleware("http")
Async route          | async (req, res) => {}            | async def fn():
Docs                 | manual swagger-ui setup           | /docs (auto-generated!)
Validation           | zod/joi manually                  | Pydantic (automatic)
Type safety          | TypeScript                        | type hints + Pydantic
"""
