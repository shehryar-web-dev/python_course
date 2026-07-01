"""
Phase 6 — Database Interview Questions & Answers
Run: python q_and_a.py

Q1. What is the N+1 query problem and how does SQLAlchemy help avoid it?
Q2. What's the difference between SQLAlchemy Core and ORM?
Q3. How do you handle database connection pooling in FastAPI?
Q4. When would you choose MongoDB over PostgreSQL?
Q5. What is the difference between `session.flush()` and `session.commit()`?
Q6. How does Alembic know what changed between your models and the DB?
Q7. What are SQLAlchemy's lazy loading strategies?
Q8. How do you test FastAPI endpoints that use a real database?
"""

# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q1: N+1 Query Problem")
print("=" * 60)

Q1 = """
N+1 problem: load N objects, then make 1 extra query PER object
to fetch related data. Total = N+1 queries.

Classic example:
    users = session.execute(select(User)).scalars().all()  # 1 query
    for user in users:
        print(user.tasks)  # fires 1 query PER user = N queries
    # Total: 1 + N queries

Fix with selectinload (2 total queries regardless of N):
    stmt = select(User).options(selectinload(User.tasks))
    users = session.execute(stmt).scalars().all()
    for user in users:
        print(user.tasks)  # already loaded — 0 extra queries
    # Total: 2 queries (1 for users, 1 for all their tasks)

Fix with joinedload (1 query with JOIN):
    stmt = select(User).options(joinedload(User.tasks))
    # produces: SELECT * FROM users LEFT JOIN tasks ON ...

selectinload vs joinedload:
  selectinload → 2 queries, avoids cartesian product (use for collections)
  joinedload   → 1 query with JOIN (use for many-to-one / one-to-one)
"""
print(Q1)

# Demo
from sqlalchemy import create_engine, select, func, String, Integer, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session, selectinload

engine = create_engine("sqlite:///:memory:", echo=False)

class Base(DeclarativeBase): pass

class User(Base):
    __tablename__ = "users"
    id:    Mapped[int] = mapped_column(primary_key=True)
    name:  Mapped[str] = mapped_column(String(50))
    tasks: Mapped[list["Task"]] = relationship("Task", back_populates="owner")

class Task(Base):
    __tablename__ = "tasks"
    id:       Mapped[int] = mapped_column(primary_key=True)
    title:    Mapped[str] = mapped_column(String(100))
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    owner:    Mapped["User"] = relationship("User", back_populates="tasks")

Base.metadata.create_all(engine)

with Session(engine) as s:
    alice = User(name="Alice")
    s.add(alice)
    s.flush()
    s.add_all([Task(title="T1", owner=alice), Task(title="T2", owner=alice)])
    s.commit()

with Session(engine) as s:
    stmt = select(User).options(selectinload(User.tasks))
    users = s.execute(stmt).scalars().all()
    for u in users:
        assert len(u.tasks) == 2
    print(f"  selectinload: loaded {len(users[0].tasks)} tasks without N+1 ✓\n")


# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q2: SQLAlchemy Core vs ORM")
print("=" * 60)

Q2 = """
Core  — SQL expression language:
  - Works with Table objects and Column references
  - Returns Row objects (like named tuples), not Python class instances
  - Good for: bulk operations, complex SQL, migrations, raw performance
  - Like Knex.js query builder

  conn.execute(select(users_table).where(users_table.c.id == 1))

ORM   — Object-Relational Mapper:
  - Works with Python classes (User, Task)
  - Returns model instances with methods and relationships
  - Good for: CRUD APIs, when you need relationship traversal
  - Like Sequelize / Prisma

  session.get(User, 1)
  session.execute(select(User).where(User.id == 1)).scalar_one()

Both can be used together — e.g. bulk UPDATE via Core in an app
that uses ORM for reads. SQLAlchemy 2.0 unified the Core and ORM
query APIs (both use select(), where(), etc.).
"""
print(Q2)


# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q3: Connection Pooling in FastAPI")
print("=" * 60)

Q3 = """
SQLAlchemy manages a connection pool automatically.
create_engine() creates the pool; you tune it with:

  engine = create_engine(
      DATABASE_URL,
      pool_size=10,          # permanent connections in pool
      max_overflow=20,       # extra connections allowed under load
      pool_timeout=30,       # seconds to wait for a connection
      pool_recycle=3600,     # recycle connections after 1 hour
  )

FastAPI + pooling flow per request:
  1. get_db() calls SessionLocal()
  2. Session acquires a connection FROM the pool (not a new connect)
  3. Route handler runs
  4. get_db()'s finally block closes the Session
  5. Session RETURNS the connection TO the pool (not actually closed)

For SQLite (development only):
  connect_args={"check_same_thread": False}
  (SQLite defaults to single-thread; this allows FastAPI's thread pool)

For PostgreSQL (production):
  uv add psycopg2-binary   # sync
  uv add asyncpg           # async with AsyncSession

  engine = create_engine("postgresql+psycopg2://user:pw@host/db",
                         pool_size=10, max_overflow=5)

Pool exhaustion: if all connections are in use and pool_size + max_overflow
is reached, new requests wait up to pool_timeout seconds, then raise.
Fix: increase pool_size or optimize slow queries.
"""
print(Q3)


# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q4: MongoDB vs PostgreSQL")
print("=" * 60)

Q4 = """
Choose PostgreSQL when:
  ✅ You need ACID transactions (financial, inventory)
  ✅ Schema is relatively stable and well-defined
  ✅ You need complex JOINs (relational data)
  ✅ Team knows SQL
  ✅ You want pgvector for AI embeddings (Phase 10)

Choose MongoDB when:
  ✅ Schema evolves rapidly (early-stage startup)
  ✅ Data is naturally hierarchical / nested (e.g., product catalog with
     variable attributes, CMS content, user event logs)
  ✅ Horizontal scaling is a primary concern (MongoDB shards easily)
  ✅ Your data IS documents (no need to decompose into tables)
  ❌ NOT for: joins between collections, strict consistency, financial data

The "just use MongoDB for everything" era is over.
PostgreSQL with JSONB can store semi-structured data AND give you
SQL + indexes + ACID. Start with PostgreSQL.

Python libraries:
  PyMongo  → sync  (like official Node.js driver)
  Motor    → async (same API, async/await)
  Beanie   → ODM using Pydantic models (like Mongoose for FastAPI)
"""
print(Q4)


# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q5: flush() vs commit()")
print("=" * 60)

Q5 = """
session.flush():
  - Sends pending SQL to the DB (INSERT/UPDATE/DELETE)
  - Still inside the same transaction — not yet permanent
  - Useful when you need the DB-generated ID before committing
    (e.g., create a User, get user.id, then create related records)
  - Does NOT release the transaction

session.commit():
  - Flushes + permanently writes to the DB
  - Releases the transaction
  - Makes changes visible to other DB connections

session.rollback():
  - Undoes everything since the last commit/flush

Example where flush() is needed:
    user = User(username="alice")
    session.add(user)
    session.flush()       # user.id is now populated from DB autoincrement
    post = Post(title="Hi", author_id=user.id)   # needs user.id
    session.add(post)
    session.commit()      # both saved atomically
"""
print(Q5)

with Session(engine) as s:
    u = User(name="Demo")
    s.add(u)
    assert u.id is None, "No ID before flush"
    s.flush()
    assert u.id is not None, "ID available after flush"
    print(f"  After flush: u.id = {u.id} ✓")
    s.rollback()   # undo — not committed


# ─────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("Q6: How Alembic detects schema changes")
print("=" * 60)

Q6 = """
Alembic compares two things:
  1. target_metadata (your current SQLAlchemy models in Python)
  2. The actual DB schema (inspected via INFORMATION_SCHEMA / PRAGMA)

When you run `alembic revision --autogenerate -m "description"`:
  1. Alembic connects to the DB and inspects current tables/columns/indexes
  2. It also reads Base.metadata from your Python code
  3. It diffs the two and generates upgrade()/downgrade() functions

Things Alembic detects automatically:
  ✅ New tables / dropped tables
  ✅ New columns / dropped columns
  ✅ Column type changes (with compare_type=True)
  ✅ New/dropped indexes
  ✅ ForeignKey changes

Things Alembic does NOT detect:
  ❌ Data changes (backfills must be written manually)
  ❌ Complex index changes (sometimes need manual review)
  ❌ Server defaults (needs compare_server_default=True)
  ❌ Stored procedures, triggers, custom types

ALWAYS review autogenerated migrations before applying.
Alembic can generate incorrect migrations for complex changes.
"""
print(Q6)


# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q7: SQLAlchemy Lazy Loading Strategies")
print("=" * 60)

Q7 = """
lazy="select" (default):
  - Loads related objects with a new SELECT when first accessed
  - Causes N+1 if done in a loop
  - Good: when you sometimes don't need the related data

lazy="joined" (joinedload):
  - Loads related objects via JOIN in the same query
  - Good: many-to-one / one-to-one relationships
  - Bad: collections (produces cartesian product → duplicate parent rows)

lazy="selectin" (selectinload):
  - Loads related objects with a second SELECT ... WHERE id IN (...)
  - Good: one-to-many / many-to-many collections
  - Best choice for collections

lazy="dynamic" (legacy):
  - Returns a Query object, not a list
  - Deprecated in SQLAlchemy 2.0

lazy="raise":
  - Raises an error if accessed outside a session
  - Forces explicit eager loading (catches N+1 at dev time)

Set per-query (recommended) vs per-relationship:
  Per-query:        select(User).options(selectinload(User.tasks))
  Per-relationship: tasks = relationship("Task", lazy="selectin")

Use per-query — it's more explicit and doesn't bake loading
strategy into the model definition.
"""
print(Q7)


# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("Q8: Testing FastAPI with Real Database")
print("=" * 60)

Q8 = """
The key pattern: dependency_overrides

  # conftest.py
  TEST_ENGINE = create_engine("sqlite:///:memory:", ...)
  TestSession = sessionmaker(bind=TEST_ENGINE)

  @pytest.fixture
  def client():
      Base.metadata.create_all(TEST_ENGINE)

      def override_get_db():         # replaces the real get_db
          db = TestSession()
          try:
              yield db
          finally:
              db.close()

      app.dependency_overrides[get_db] = override_get_db
      with TestClient(app) as c:
          yield c
      app.dependency_overrides.clear()
      Base.metadata.drop_all(TEST_ENGINE)

Why this is better than mocking:
  ✅ Tests run real SQL queries
  ✅ Catches schema bugs (wrong column names, missing indexes)
  ✅ Tests your Alembic migrations implicitly (same schema)
  ✅ SQLite is fast and needs no server

Isolation between tests:
  - Use autouse=True fixture to drop/recreate tables between tests
  - Or use transactions that rollback after each test:
      @pytest.fixture
      def db():
          conn = engine.connect()
          trans = conn.begin()
          yield Session(bind=conn)
          trans.rollback()    # ← never commits — perfect isolation
          conn.close()
"""
print(Q8)

print("─" * 60)
print("All 8 Q&As complete! Key takeaways:")
print("  1. selectinload() fixes N+1 for collections")
print("  2. Core = SQL builder; ORM = Python objects")
print("  3. SQLAlchemy manages the connection pool automatically")
print("  4. PostgreSQL first; MongoDB for document-heavy / schemaless data")
print("  5. flush() = send to DB (not committed); commit() = permanent")
print("  6. Alembic diffs Python models vs DB schema — always review output")
print("  7. Use selectinload() per-query, not lazy='selectin' on the model")
print("  8. dependency_overrides[get_db] = test_db is the standard test pattern")
