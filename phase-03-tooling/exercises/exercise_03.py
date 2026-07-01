# ============================================================
# EXERCISE 3 — pytest fixtures with temporary SQLite database
# ============================================================
# Write a test suite for a simple UserRepository class.
# You must use fixtures for setup/teardown.
#
# Run: uv run pytest exercise_03.py -v
# ============================================================
import sqlite3
import tempfile
import os
import pytest


# ── The code under test ──────────────────────────────────────

class UserRepository:
    """Simple user storage backed by SQLite."""

    def __init__(self, connection: sqlite3.Connection):
        self.conn = connection
        self._init_schema()

    def _init_schema(self) -> None:
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id    INTEGER PRIMARY KEY AUTOINCREMENT,
                name  TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                age   INTEGER
            )
        """)
        self.conn.commit()

    def create(self, name: str, email: str, age: int) -> dict:
        cursor = self.conn.execute(
            "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
            (name, email, age)
        )
        self.conn.commit()
        return {"id": cursor.lastrowid, "name": name, "email": email, "age": age}

    def get_by_id(self, user_id: int) -> dict | None:
        row = self.conn.execute(
            "SELECT id, name, email, age FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if row is None:
            return None
        return {"id": row[0], "name": row[1], "email": row[2], "age": row[3]}

    def get_by_email(self, email: str) -> dict | None:
        row = self.conn.execute(
            "SELECT id, name, email, age FROM users WHERE email = ?", (email,)
        ).fetchone()
        if row is None:
            return None
        return {"id": row[0], "name": row[1], "email": row[2], "age": row[3]}

    def list_all(self) -> list[dict]:
        rows = self.conn.execute("SELECT id, name, email, age FROM users").fetchall()
        return [{"id": r[0], "name": r[1], "email": r[2], "age": r[3]} for r in rows]

    def delete(self, user_id: int) -> bool:
        cursor = self.conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
        self.conn.commit()
        return cursor.rowcount > 0


# ── YOUR FIXTURES ─────────────────────────────────────────────
# Write these fixtures:
#
# 1. `db_connection` — creates a temp SQLite file, yields the connection,
#    closes and deletes the file after the test.
#
# 2. `repo` — depends on `db_connection`, yields a UserRepository instance.
#
# 3. `seeded_repo` — depends on `repo`, inserts 3 sample users,
#    yields the populated repo. (scope: function — fresh data per test)

@pytest.fixture
def db_connection():
    # YOUR CODE HERE
    pass

@pytest.fixture
def repo(db_connection):
    # YOUR CODE HERE
    pass

@pytest.fixture
def seeded_repo(repo):
    # Insert: Alice (30), Bob (25), Charlie (22)
    # YOUR CODE HERE
    pass


# ── YOUR TESTS ────────────────────────────────────────────────
# Write tests for each method. Use the fixtures above.

def test_create_user(repo):
    # YOUR CODE HERE
    pass

def test_get_by_id_exists(seeded_repo):
    # YOUR CODE HERE
    pass

def test_get_by_id_not_found(repo):
    # YOUR CODE HERE
    pass

def test_get_by_email(seeded_repo):
    # YOUR CODE HERE
    pass

def test_list_all_empty(repo):
    # YOUR CODE HERE
    pass

def test_list_all_seeded(seeded_repo):
    # Should return 3 users
    # YOUR CODE HERE
    pass

def test_delete_existing(seeded_repo):
    # YOUR CODE HERE
    pass

def test_delete_nonexistent(repo):
    # Should return False
    # YOUR CODE HERE
    pass

def test_duplicate_email_raises(repo):
    # Inserting same email twice should raise sqlite3.IntegrityError
    # YOUR CODE HERE
    pass
