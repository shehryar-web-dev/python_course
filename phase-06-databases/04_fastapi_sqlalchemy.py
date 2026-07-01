"""
Phase 6 — Lesson 4: FastAPI + SQLAlchemy Integration

Key pattern: the DB session is a FastAPI dependency.
Each request gets its own session, which is closed when the request ends.

Two styles:
  Sync   — `def` routes + Session — simpler, works with SQLite
  Async  — `async def` routes + AsyncSession — needed for production Postgres

This lesson shows BOTH patterns side-by-side.
"""
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.testclient import TestClient
from pydantic import BaseModel, EmailStr
from sqlalchemy import String, Integer, DateTime, create_engine, select
from sqlalchemy.orm import (
    DeclarativeBase, Mapped, mapped_column, Session, sessionmaker,
)

# ─────────────────────────────────────────────────────────────
# PART A — SYNC SQLAlchemy + FastAPI
# (Same thread-pool model as Express sync operations in Node)
# ─────────────────────────────────────────────────────────────

# ── Database setup ────────────────────────────────────────────
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},  # needed for SQLite only
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


class UserDB(Base):
    __tablename__ = "users"
    id:         Mapped[int] = mapped_column(primary_key=True)
    username:   Mapped[str] = mapped_column(String(50), unique=True)
    email:      Mapped[str] = mapped_column(String(100), unique=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )


Base.metadata.create_all(engine)


# ── Pydantic schemas ──────────────────────────────────────────
# IMPORTANT: Keep Pydantic schemas SEPARATE from SQLAlchemy models.
# SQLAlchemy model = DB table structure
# Pydantic schema  = API request/response contract

class UserCreate(BaseModel):
    username: str
    email: str


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

    model_config = {"from_attributes": True}  # allows UserOut.model_validate(db_obj)


# ── DB Dependency — the FastAPI way ──────────────────────────
# This is like Express's db middleware, but per-route and testable.
# The `yield` makes it a generator dep — cleanup runs after the response.

def get_db():
    """
    Yield a DB session for the duration of one request.

    Express equivalent:
      app.use((req, res, next) => {
        req.db = new Session();
        res.on('finish', () => req.db.close());
        next();
      })

    FastAPI:
      session is created → route runs → session closes (even on error)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── App ───────────────────────────────────────────────────────
app = FastAPI(title="FastAPI + SQLAlchemy (Sync)")


@app.post("/users", response_model=UserOut, status_code=201)
def create_user(body: UserCreate, db: Session = Depends(get_db)) -> UserOut:
    existing = db.execute(select(UserDB).where(UserDB.username == body.username)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="Username taken")

    user = UserDB(username=body.username, email=body.email)
    db.add(user)
    db.commit()
    db.refresh(user)    # reload from DB to get id, created_at
    return UserOut.model_validate(user)


@app.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int, db: Session = Depends(get_db)) -> UserOut:
    user = db.get(UserDB, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return UserOut.model_validate(user)


@app.get("/users", response_model=list[UserOut])
def list_users(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
) -> list[UserOut]:
    users = db.execute(select(UserDB).offset(skip).limit(limit)).scalars().all()
    return [UserOut.model_validate(u) for u in users]


@app.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: int, db: Session = Depends(get_db)) -> None:
    user = db.get(UserDB, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()


# ── Tests ─────────────────────────────────────────────────────
print("=" * 60)
print("PART A — Sync FastAPI + SQLAlchemy (SQLite)")
print("=" * 60)

client = TestClient(app)

r = client.post("/users", json={"username": "alice", "email": "alice@ex.com"})
assert r.status_code == 201
alice_id = r.json()["id"]
print(f"Created user: {r.json()}")

r = client.get(f"/users/{alice_id}")
assert r.status_code == 200
assert r.json()["username"] == "alice"
print(f"Fetched user: {r.json()['username']}")

r = client.post("/users", json={"username": "alice", "email": "alice2@ex.com"})
assert r.status_code == 400
print("Duplicate username → 400 ✓")

r = client.delete(f"/users/{alice_id}")
assert r.status_code == 204
assert client.get(f"/users/{alice_id}").status_code == 404
print("Delete + 404 verification ✓")


# ─────────────────────────────────────────────────────────────
# PART B — ASYNC SQLAlchemy pattern (concept demo)
# In production you'd use asyncpg + AsyncSession
# ─────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("PART B — Async SQLAlchemy (pattern reference)")
print("=" * 60)

async_pattern = """
# Install: uv add sqlalchemy[asyncio] asyncpg

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

engine = create_async_engine(
    "postgresql+asyncpg://user:pass@localhost/db",
    echo=True,
)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db():                       # async generator dep
    async with AsyncSessionLocal() as session:
        yield session                     # auto-closes on exit


@app.get("/users/{user_id}")
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
):
    user = await db.get(UserDB, user_id)  # note: await
    if user is None:
        raise HTTPException(404, "Not found")
    return UserOut.model_validate(user)


@app.get("/users")
async def list_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(UserDB))   # await the execute
    users = result.scalars().all()
    return [UserOut.model_validate(u) for u in users]

Key differences sync vs async:
  sync:  db.execute(...)       async: await db.execute(...)
  sync:  db.get(Model, id)     async: await db.get(Model, id)
  sync:  db.commit()           async: await db.commit()
  sync:  db.refresh(obj)       async: await db.refresh(obj)
"""
print(async_pattern)


# ── Dependency override in tests ─────────────────────────────
print("=" * 60)
print("PART C — Testing: override the DB dependency")
print("=" * 60)

testing_pattern = """
# In conftest.py:
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from myapp.main import app
from myapp.database import get_db, Base

TEST_DB_URL = "sqlite:///:memory:"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(bind=test_engine)

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(test_engine)
    yield
    Base.metadata.drop_all(test_engine)

@pytest.fixture
def client():
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db   # ← key line
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

# Now your tests hit an in-memory SQLite instead of your real DB.
# This is safer and faster than mocking — it tests REAL SQL queries.
"""
print(testing_pattern)

print("Lesson 4 complete — run lesson 5 for Redis and NoSQL!")
