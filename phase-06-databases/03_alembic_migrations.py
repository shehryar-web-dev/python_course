"""
Phase 6 — Lesson 3: Alembic Migrations

Alembic is the database migration tool for SQLAlchemy.
It tracks schema changes with version files, like Git for your DB schema.

JS comparison:
  Alembic  ≈ Sequelize migrations / Prisma Migrate / Knex migrations
  alembic upgrade head  ≈  npx prisma migrate deploy

This file explains the workflow and demonstrates what Alembic generates.
To run Alembic for real, you need the CLI (see the project/ folder).
"""

# ── 1. Why migrations? ────────────────────────────────────────
print("=" * 60)
print("1. WHY MIGRATIONS?")
print("=" * 60)

why = """
Problem: Your SQLAlchemy models define what the schema SHOULD be.
But the database already HAS a schema. How do you sync them safely?

Base.metadata.create_all(engine)  → creates tables that DON'T EXIST yet
                                    but NEVER alters existing tables

If you add a column to your model, create_all() does NOTHING to the
existing table. You need migrations.

Without migrations (bad):
  - Drop and recreate tables → lose all data
  - Write raw ALTER TABLE SQL manually → error-prone, not tracked

With Alembic (good):
  - Auto-detects changes between your models and current DB state
  - Generates reversible migration scripts
  - Tracks which migrations have been applied (alembic_version table)
  - Can roll back: alembic downgrade -1
"""
print(why)


# ── 2. CLI workflow ───────────────────────────────────────────
print("=" * 60)
print("2. ALEMBIC CLI WORKFLOW")
print("=" * 60)

workflow = """
One-time setup:
  uv add alembic
  alembic init alembic           # creates alembic/ folder + alembic.ini

Edit alembic/env.py:
  from myapp.models import Base  # import your models
  target_metadata = Base.metadata

Daily workflow:
  1. Edit your SQLAlchemy models (add a column, create a table, etc.)
  2. Generate migration:
       alembic revision --autogenerate -m "add phone_number to users"
  3. Review the generated file in alembic/versions/
  4. Apply migration:
       alembic upgrade head
  5. Roll back if needed:
       alembic downgrade -1      # one step back
       alembic downgrade base    # back to empty

Useful commands:
  alembic current               # which migration is applied?
  alembic history --verbose     # all migrations
  alembic heads                 # latest revision(s)
  alembic show <revision>       # show a specific revision

JS comparison:
  alembic revision --autogenerate  ≈  npx prisma migrate dev
  alembic upgrade head             ≈  npx prisma migrate deploy
  alembic downgrade -1             ≈  npx prisma migrate revert (no direct equiv)
"""
print(workflow)


# ── 3. What a generated migration looks like ─────────────────
print("=" * 60)
print("3. GENERATED MIGRATION FILE (example)")
print("=" * 60)

example_migration = '''
# File: alembic/versions/a1b2c3d4e5f6_add_phone_to_users.py
"""add phone_number to users

Revision ID: a1b2c3d4e5f6
Revises: 9z8y7x6w5v4u    ← previous migration
Create Date: 2026-07-01 12:00:00
"""
from alembic import op
import sqlalchemy as sa

revision = "a1b2c3d4e5f6"
down_revision = "9z8y7x6w5v4u"  # linked list of migrations
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Forward migration — applied by `alembic upgrade head`"""
    op.add_column(
        "users",
        sa.Column("phone_number", sa.String(20), nullable=True),
    )
    # Alembic also generates create_table, drop_column, create_index, etc.


def downgrade() -> None:
    """Reverse migration — applied by `alembic downgrade -1`"""
    op.drop_column("users", "phone_number")
'''
print(example_migration)


# ── 4. Programmatic migration demo (no CLI needed) ────────────
print("=" * 60)
print("4. PROGRAMMATIC DEMO — simulating what Alembic does")
print("=" * 60)

from sqlalchemy import create_engine, text, inspect

engine = create_engine("sqlite:///:memory:", echo=False)

# Simulate "initial schema"
with engine.connect() as conn:
    conn.execute(text("""
        CREATE TABLE users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email    TEXT NOT NULL UNIQUE
        )
    """))
    conn.execute(text("INSERT INTO users (username, email) VALUES ('alice', 'alice@ex.com')"))
    conn.commit()

inspector = inspect(engine)
cols_before = [c["name"] for c in inspector.get_columns("users")]
print(f"Columns BEFORE migration: {cols_before}")

# Simulate what alembic upgrade does (add_column)
with engine.connect() as conn:
    conn.execute(text("ALTER TABLE users ADD COLUMN phone_number TEXT"))
    conn.commit()

cols_after = [c["name"] for c in inspector.get_columns("users")]
print(f"Columns AFTER  migration: {cols_after}")

# Simulate downgrade (drop column — SQLite doesn't support DROP COLUMN easily,
# Alembic uses a table rebuild strategy for SQLite)
print("\nIn PostgreSQL, downgrade drops the column directly.")
print("In SQLite, Alembic rebuilds the table without that column.")


# ── 5. alembic.ini key settings ──────────────────────────────
print("\n" + "=" * 60)
print("5. alembic.ini — key settings")
print("=" * 60)

ini_example = """
[alembic]
script_location = alembic

# For SQLite:
sqlalchemy.url = sqlite:///./taskapi.db

# For PostgreSQL (read from env):
# sqlalchemy.url = postgresql+psycopg://%(DB_USER)s:%(DB_PASS)s@%(DB_HOST)s/%(DB_NAME)s

# Always use env vars in production:
# In alembic/env.py you can override with:
#   config.set_main_option("sqlalchemy.url", os.getenv("DATABASE_URL"))
"""
print(ini_example)


# ── 6. env.py pattern ────────────────────────────────────────
print("=" * 60)
print("6. alembic/env.py — connecting models to Alembic")
print("=" * 60)

env_pattern = """
# alembic/env.py (key parts)
from myapp.database import Base      # your DeclarativeBase
from myapp import models             # ensure all models are imported!

target_metadata = Base.metadata      # Alembic reads this to detect changes

# If using async engine:
from sqlalchemy.ext.asyncio import AsyncEngine

def run_migrations_online():
    connectable = engine_from_config(...)
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,          # detect column type changes
            compare_server_default=True # detect default changes
        )
        with context.begin_transaction():
            context.run_migrations()

# ⚠️ IMPORTANT: import ALL model modules before Alembic runs.
# If a model isn't imported, Alembic won't know it exists.
# Common mistake: adding a new model file but forgetting to import it in env.py.
"""
print(env_pattern)

print("Lesson 3 complete — run lesson 4 for FastAPI + SQLAlchemy integration!")
