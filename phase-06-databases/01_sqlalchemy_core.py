"""
Phase 6 — Lesson 1: SQLAlchemy Core

SQLAlchemy has two layers:
  Core  → SQL expression language (like a thin wrapper over SQL)
  ORM   → Object-Relational Mapper (maps Python classes to tables)

This file covers Core: engines, connections, executing SQL.
Lesson 2 covers the ORM.

JS comparison:
  SQLAlchemy Core ≈ Knex.js (query builder)
  SQLAlchemy ORM  ≈ Sequelize / Prisma
"""
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime,
    MetaData, Table, create_engine, text, insert, select, update, delete,
)
from datetime import datetime, timezone

# ── 1. Engine — the connection pool ──────────────────────────
# create_engine() is like creating a pool in Node's `pg` or `mysql2`
# "sqlite:///./demo.db"   → file-based SQLite
# "sqlite:///:memory:"    → in-memory (perfect for demos / tests)
# "postgresql+psycopg://user:pw@localhost/dbname"  → Postgres
# "mysql+pymysql://user:pw@localhost/dbname"        → MySQL

engine = create_engine(
    "sqlite:///:memory:",
    echo=True,      # prints every SQL statement — like query logging in Knex
)

print("=" * 60)
print("1. ENGINE — connection pool")
print("=" * 60)
print(f"Engine dialect: {engine.dialect.name}")
print(f"Driver:         {engine.dialect.driver}")


# ── 2. MetaData — schema definition ──────────────────────────
# MetaData is a registry of all table definitions
# Like your Prisma schema.prisma or Sequelize model definitions

metadata = MetaData()

users_table = Table(
    "users",
    metadata,
    Column("id",         Integer,  primary_key=True, autoincrement=True),
    Column("username",   String(50), nullable=False, unique=True),
    Column("email",      String(100), nullable=False, unique=True),
    Column("is_active",  Boolean,  default=True),
    Column("created_at", DateTime, default=lambda: datetime.now(timezone.utc)),
)

posts_table = Table(
    "posts",
    metadata,
    Column("id",         Integer,  primary_key=True, autoincrement=True),
    Column("title",      String(200), nullable=False),
    Column("body",       String,   nullable=False),
    Column("author_id",  Integer,  nullable=False),  # FK to users.id
)

# Create all tables in the DB
metadata.create_all(engine)

print("\n" + "=" * 60)
print("2. METADATA — table definitions")
print("=" * 60)
print(f"Registered tables: {list(metadata.tables.keys())}")


# ── 3. Connection — executing SQL ─────────────────────────────
# with engine.connect() is like Node's pool.query() but as a context manager
# connection.commit() required for write ops (unlike autocommit in raw psycopg)

print("\n" + "=" * 60)
print("3. CONNECTIONS — executing statements")
print("=" * 60)

with engine.connect() as conn:
    # --- INSERT ---
    # SQLAlchemy builds parameterized queries automatically (no SQL injection risk)
    conn.execute(insert(users_table).values(
        username="alice", email="alice@example.com"
    ))
    conn.execute(insert(users_table).values(
        username="bob", email="bob@example.com"
    ))
    conn.commit()  # don't forget!

    # --- SELECT ---
    result = conn.execute(select(users_table))
    rows = result.fetchall()
    print(f"Inserted {len(rows)} users")
    for row in rows:
        print(f"  {row.id}: {row.username} ({row.email})")

    # --- WHERE clause ---
    stmt = select(users_table).where(users_table.c.username == "alice")
    alice = conn.execute(stmt).fetchone()
    print(f"\nalice.id = {alice.id}")

    # --- UPDATE ---
    conn.execute(
        update(users_table)
        .where(users_table.c.username == "bob")
        .values(is_active=False)
    )
    conn.commit()

    # --- DELETE ---
    conn.execute(
        delete(users_table).where(users_table.c.username == "bob")
    )
    conn.commit()

    remaining = conn.execute(select(users_table)).fetchall()
    print(f"\nAfter delete: {len(remaining)} user(s) left")


# ── 4. Raw SQL with text() ────────────────────────────────────
# text() lets you write raw SQL — but always use :param bindings, never f-strings
# JS equivalent: pool.query('SELECT $1', [value])

print("\n" + "=" * 60)
print("4. RAW SQL with text()")
print("=" * 60)

with engine.connect() as conn:
    # WRONG (SQL injection risk):  f"WHERE username = '{username}'"
    # RIGHT: use :param_name
    result = conn.execute(
        text("SELECT id, username FROM users WHERE username = :name"),
        {"name": "alice"},
    )
    row = result.fetchone()
    print(f"Raw SQL found: {row}")


# ── 5. Transactions ───────────────────────────────────────────
# begin_nested() = savepoints; begin() = explicit transaction block

print("\n" + "=" * 60)
print("5. TRANSACTIONS")
print("=" * 60)

with engine.begin() as conn:           # engine.begin() auto-commits on success
    conn.execute(insert(users_table).values(username="carol", email="carol@ex.com"))
    conn.execute(insert(users_table).values(username="dave",  email="dave@ex.com"))
    # if any statement raises, the whole block rolls back automatically

with engine.connect() as conn:
    count = conn.execute(text("SELECT COUNT(*) FROM users")).scalar()
    print(f"Users after transaction: {count}")


# ── 6. Core vs ORM summary ───────────────────────────────────
print("\n" + "=" * 60)
print("6. WHEN TO USE CORE vs ORM")
print("=" * 60)
summary = """
Use SQLAlchemy CORE when:
  - Bulk inserts / updates (faster, no object overhead)
  - Complex raw SQL queries that are hard to express in ORM
  - Data migration scripts
  - When you don't need Python objects — just dict-like rows

Use SQLAlchemy ORM when:  ← most of the time
  - Building a FastAPI app with models
  - Need relationships (user.posts, post.author)
  - Want Python class instances with methods
  - Prefer Prisma/Sequelize style development

JS analogy:
  Core  = knex('users').where({ active: true }).select()
  ORM   = User.findAll({ where: { active: true } })   // Sequelize
"""
print(summary)

print("Lesson 1 complete — run lesson 2 for the ORM!")
