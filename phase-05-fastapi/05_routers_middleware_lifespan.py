# ============================================================
# PHASE 5 — LESSON 5: Routers, Middleware & Lifespan
# ============================================================
# Run: uvicorn 05_routers_middleware_lifespan:app --reload
# ============================================================
import time
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, APIRouter, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

logger = logging.getLogger(__name__)


# ══════════════════════════════════════════════════════════════
# 1. LIFESPAN — startup and shutdown logic
# ══════════════════════════════════════════════════════════════
# JS equivalent: server.listen(8000, () => {}) + process.on('SIGTERM', cleanup)
#
# Use for: DB connection pools, loading ML models, warming caches

fake_db_pool = {}   # simulated connection pool
fake_ml_model = {}  # simulated ML model

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── STARTUP ──────────────────────────────────────────────
    logger.info("Starting up...")

    # Connect to DB pool
    fake_db_pool["conn"] = "postgresql://..."
    logger.info("Database pool connected")

    # Load ML model (would be: model = load_model("model.pt"))
    fake_ml_model["classifier"] = lambda x: "positive"
    logger.info("ML model loaded")

    yield   # app is running — handle requests here

    # ── SHUTDOWN ─────────────────────────────────────────────
    logger.info("Shutting down...")
    fake_db_pool.clear()    # close connections
    fake_ml_model.clear()
    logger.info("Cleanup complete")

app = FastAPI(title="Routers Demo", lifespan=lifespan)


# ══════════════════════════════════════════════════════════════
# 2. ROUTERS — like Express Router
# ══════════════════════════════════════════════════════════════
# JS Express:
#   const userRouter = express.Router()
#   userRouter.get('/', handler)
#   app.use('/users', userRouter)
#
# FastAPI:
#   router = APIRouter(prefix="/users", tags=["users"])
#   @router.get("/")
#   app.include_router(router)

# ── Users router ─────────────────────────────────────────────
users_router = APIRouter(
    prefix="/users",
    tags=["users"],            # groups routes in /docs
)

@users_router.get("/")
def list_users():
    return [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]

@users_router.get("/{user_id}")
def get_user(user_id: int):
    return {"id": user_id, "name": f"User #{user_id}"}

@users_router.post("/", status_code=201)
def create_user(name: str):
    return {"id": 99, "name": name}

@users_router.delete("/{user_id}", status_code=204)
def delete_user(user_id: int):
    return None


# ── Tasks router ─────────────────────────────────────────────
tasks_router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
)

@tasks_router.get("/")
def list_tasks(user_id: int | None = None):
    tasks = [
        {"id": 1, "title": "Write tests", "user_id": 1},
        {"id": 2, "title": "Deploy app",  "user_id": 2},
    ]
    if user_id:
        tasks = [t for t in tasks if t["user_id"] == user_id]
    return tasks

@tasks_router.post("/", status_code=201)
def create_task(title: str, user_id: int):
    return {"id": 99, "title": title, "user_id": user_id}


# ── Admin router (with dependencies applied to ALL routes) ────
from fastapi import Depends

def require_admin_key(x_admin_key: str = ...) -> None:
    """Simple API key check for admin routes."""
    from fastapi import Header
    if x_admin_key != "admin-secret":
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Invalid admin key")

admin_router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(require_admin_key)],   # applies to ALL admin routes
)

@admin_router.get("/stats")
def get_stats():
    return {"users": 100, "tasks": 450, "active_sessions": 23}

@admin_router.get("/logs")
def get_logs():
    return {"logs": ["Started", "User created", "Task deleted"]}


# ── Register all routers ──────────────────────────────────────
app.include_router(users_router)
app.include_router(tasks_router)
app.include_router(admin_router)

# Result:
# GET  /users/          → list_users
# GET  /users/{id}      → get_user
# POST /users/          → create_user
# GET  /tasks/          → list_tasks
# GET  /admin/stats     → get_stats  (requires X-Admin-Key header)


# ══════════════════════════════════════════════════════════════
# 3. MIDDLEWARE
# ══════════════════════════════════════════════════════════════

# ── Request/Response logging middleware ──────────────────────
@app.middleware("http")
async def request_logger(request: Request, call_next) -> Response:
    start = time.perf_counter()
    request_id = request.headers.get("X-Request-ID", "no-id")

    logger.info(f"→ {request.method} {request.url.path} [{request_id}]")

    response = await call_next(request)

    elapsed_ms = (time.perf_counter() - start) * 1000
    logger.info(f"← {response.status_code} ({elapsed_ms:.1f}ms) [{request_id}]")

    # Add custom response header:
    response.headers["X-Process-Time-Ms"] = f"{elapsed_ms:.1f}"
    response.headers["X-Request-ID"] = request_id
    return response

# ── Add header middleware ─────────────────────────────────────
@app.middleware("http")
async def add_security_headers(request: Request, call_next) -> Response:
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


# ── CORS middleware ───────────────────────────────────────────
# JS Express: app.use(cors({ origin: 'http://localhost:3000' }))
# FastAPI: app.add_middleware(CORSMiddleware, ...)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",   # React dev server
        "http://localhost:5173",   # Vite dev server
        "https://myapp.com",       # production frontend
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
    expose_headers=["X-Process-Time-Ms"],
)

# GZip compression for responses > 1000 bytes:
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Middleware execution order: LIFO (Last In, First Out)
# add_middleware(A) then add_middleware(B) → B runs first on request


# ══════════════════════════════════════════════════════════════
# 4. ROOT ROUTES (not in any router)
# ══════════════════════════════════════════════════════════════

@app.get("/", tags=["root"])
def root():
    return {
        "app": "Routers Demo",
        "docs": "/docs",
        "db_connected": bool(fake_db_pool),
        "model_loaded": bool(fake_ml_model),
    }

@app.get("/health", tags=["root"])
def health():
    return {
        "status": "healthy",
        "db": "connected" if fake_db_pool else "disconnected",
    }


# ══════════════════════════════════════════════════════════════
# 5. PRODUCTION PROJECT STRUCTURE
# ══════════════════════════════════════════════════════════════
"""
myapp/
├── main.py                  ← create_app() + include_router() calls
├── config.py                ← Settings(BaseSettings)
├── lifespan.py              ← @asynccontextmanager lifespan
├── dependencies.py          ← shared deps (get_db, get_current_user)
├── models/
│   ├── __init__.py
│   ├── user.py              ← UserCreate, UserOut, UserInDB
│   └── task.py              ← TaskCreate, TaskOut, TaskInDB
├── routers/
│   ├── __init__.py
│   ├── auth.py              ← /auth/login, /auth/refresh
│   ├── users.py             ← /users CRUD
│   └── tasks.py             ← /tasks CRUD
├── services/
│   ├── __init__.py
│   ├── user_service.py      ← business logic
│   └── task_service.py
└── tests/
    ├── conftest.py
    ├── test_auth.py
    ├── test_users.py
    └── test_tasks.py

main.py pattern:
    from contextlib import asynccontextmanager
    from fastapi import FastAPI
    from .lifespan import lifespan
    from .routers import auth, users, tasks

    def create_app() -> FastAPI:
        app = FastAPI(lifespan=lifespan)
        app.include_router(auth.router)
        app.include_router(users.router)
        app.include_router(tasks.router)
        return app

    app = create_app()
"""
