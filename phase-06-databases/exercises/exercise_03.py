"""
Exercise 03 — Alembic Migration: Add Column + Backfill

Goal: Write an Alembic-style migration that:
  1. Adds a new column to an existing table
  2. Backfills the column with computed values for existing rows
  3. Demonstrates the upgrade() / downgrade() pattern

This is a self-contained simulation — no Alembic CLI needed.
We use SQLAlchemy Core to mimic what Alembic's `op` object does.

Run: python exercise_03.py
"""
from datetime import datetime, timezone
from sqlalchemy import (
    create_engine, text, Table, Column, Integer, String, Boolean, DateTime,
    MetaData, insert, select, update,
)

engine = create_engine("sqlite:///:memory:", echo=False)
metadata = MetaData()

# ── "Before" schema — users without a slug column ─────────────
users_table = Table(
    "users",
    metadata,
    Column("id",         Integer,  primary_key=True, autoincrement=True),
    Column("username",   String(50), nullable=False),
    Column("email",      String(100), nullable=False),
    Column("created_at", DateTime, default=lambda: datetime.now(timezone.utc)),
)
metadata.create_all(engine)

# Seed existing data (these rows exist BEFORE the migration)
with engine.begin() as conn:
    conn.execute(insert(users_table).values([
        {"username": "alice_smith",  "email": "alice@ex.com"},
        {"username": "bob_jones",    "email": "bob@ex.com"},
        {"username": "carol_white",  "email": "carol@ex.com"},
    ]))

print("=" * 60)
print("BEFORE migration:")
with engine.connect() as conn:
    rows = conn.execute(select(users_table)).fetchall()
    for row in rows:
        print(f"  {dict(row._mapping)}")


# ── Migration: upgrade() ──────────────────────────────────────
def upgrade(conn) -> None:
    """
    Step 1: Add the new column (nullable so existing rows don't break)
    Step 2: Backfill data for existing rows
    Step 3: Optionally make it NOT NULL after backfill

    In real Alembic this would be:
        op.add_column("users", sa.Column("slug", sa.String(60), nullable=True))
        op.execute("UPDATE users SET slug = lower(username)")
        op.alter_column("users", "slug", nullable=False)
    """
    # Step 1: Add nullable column
    conn.execute(text("ALTER TABLE users ADD COLUMN slug TEXT"))
    conn.commit()

    # Step 2: Backfill — compute slug from username
    # slug = username.lower().replace("_", "-")
    rows = conn.execute(text("SELECT id, username FROM users")).fetchall()
    for row in rows:
        slug = row.username.lower().replace("_", "-")
        conn.execute(
            text("UPDATE users SET slug = :slug WHERE id = :id"),
            {"slug": slug, "id": row.id},
        )
    conn.commit()

    print("\nMigration upgrade() complete")


def downgrade(conn) -> None:
    """
    Remove the slug column.
    SQLite doesn't support DROP COLUMN directly, so we recreate the table.
    (Real Alembic handles this automatically for SQLite.)
    """
    conn.execute(text("""
        CREATE TABLE users_backup AS
        SELECT id, username, email, created_at FROM users
    """))
    conn.execute(text("DROP TABLE users"))
    conn.execute(text("ALTER TABLE users_backup RENAME TO users"))
    conn.commit()
    print("\nMigration downgrade() complete — slug column removed")


# ── Run upgrade ───────────────────────────────────────────────
with engine.connect() as conn:
    upgrade(conn)

print("\nAFTER upgrade:")
with engine.connect() as conn:
    rows = conn.execute(text("SELECT id, username, slug FROM users")).fetchall()
    for row in rows:
        print(f"  id={row.id}  username={row.username}  slug={row.slug}")

    # Assertions
    slugs = {row.slug for row in rows}
    assert "alice-smith" in slugs,  "alice_smith → alice-smith"
    assert "bob-jones"   in slugs,  "bob_jones   → bob-jones"
    assert "carol-white" in slugs,  "carol_white → carol-white"
    assert None not in slugs,       "No NULL slugs — backfill worked"
    print("\nAll backfill assertions passed!")


# ── Run downgrade ─────────────────────────────────────────────
with engine.connect() as conn:
    downgrade(conn)

print("\nAFTER downgrade:")
with engine.connect() as conn:
    cols = [row[1] for row in conn.execute(text("PRAGMA table_info(users)")).fetchall()]
    print(f"  Columns: {cols}")
    assert "slug" not in cols, "slug column should be gone after downgrade"
    print("  Downgrade verified — slug column removed ✓")

print("\nExercise complete!")
print("""
Key patterns learned:
  1. Always add new columns as nullable first (never breaks existing rows)
  2. Backfill in a separate UPDATE after the column exists
  3. upgrade() and downgrade() must be true inverses of each other
  4. In production (PostgreSQL), use batched UPDATEs for large tables
     to avoid locking rows for too long
""")
