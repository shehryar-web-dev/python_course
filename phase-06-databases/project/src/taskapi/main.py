"""FastAPI app entry point."""
import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from taskapi.database import engine
from taskapi.models import Base
from taskapi.routers import auth, tasks, users

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")
logger = logging.getLogger("taskapi")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables if they don't exist yet
    # (In production, use Alembic instead of create_all)
    Base.metadata.create_all(bind=engine)
    logger.info("Task API v2 started — SQLAlchemy backend")
    yield
    logger.info("Task API shutting down")


app = FastAPI(
    title="Task Management API",
    description="Phase 6 — SQLAlchemy + Alembic backed REST API",
    version="0.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - start) * 1000
    logger.info("%s %s  %d  %.1fms", request.method, request.url.path,
                response.status_code, ms)
    return response


app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(users.router)


@app.get("/", tags=["health"])
def health():
    return {"status": "ok", "version": app.version, "backend": "SQLAlchemy + SQLite"}
