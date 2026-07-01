# ============================================================
# PHASE 3 — LESSON 3: Testing with pytest
# ============================================================
# pytest is Python's standard testing tool.
# JS analogy: pytest ≈ Jest, but:
#   - No describe() blocks needed (just functions, or classes if you want)
#   - No expect().toBe() — just plain `assert`
#   - Fixtures (dependency injection) are more powerful than beforeEach
#   - Parametrize replaces test.each()
#
# Install: uv add --dev pytest pytest-asyncio pytest-mock
# Run:     uv run pytest              (all tests)
#          uv run pytest -v           (verbose)
#          uv run pytest tests/test_user.py  (single file)
#          uv run pytest -k "test_create"    (tests matching pattern)
#          uv run pytest --tb=short   (shorter tracebacks)
# ============================================================
import pytest


# ══════════════════════════════════════════════════════════════
# 1. BASIC TESTS
# ══════════════════════════════════════════════════════════════
# pytest finds files named test_*.py or *_test.py
# Functions named test_* are test cases

def add(a: int, b: int) -> int:
    return a + b

def divide(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    return a / b


def test_add_positive_numbers():
    assert add(2, 3) == 5

def test_add_negative():
    assert add(-1, -1) == -2

def test_add_zero():
    assert add(0, 100) == 100

def test_divide_normal():
    assert divide(10, 2) == 5.0

def test_divide_raises_on_zero():
    with pytest.raises(ZeroDivisionError):
        divide(10, 0)

def test_divide_raises_with_message():
    with pytest.raises(ZeroDivisionError, match="Cannot divide by zero"):
        divide(10, 0)


# ══════════════════════════════════════════════════════════════
# 2. ASSERTIONS — pytest rewrites them for great error messages
# ══════════════════════════════════════════════════════════════
def test_assertion_examples():
    # Equality
    assert 1 + 1 == 2
    assert "hello".upper() == "HELLO"

    # Membership
    assert "python" in ["python", "java", "go"]
    assert 3 in range(10)

    # Comparison
    assert 10 > 5
    assert len([1, 2, 3]) == 3

    # Collections
    assert [1, 2, 3] == [1, 2, 3]
    assert {"a": 1, "b": 2} == {"b": 2, "a": 1}   # dict order doesn't matter

    # Truthiness
    assert bool("non-empty")
    assert not bool("")

    # Approximate equality (for floats)
    assert divide(1, 3) == pytest.approx(0.333, rel=1e-2)


# ══════════════════════════════════════════════════════════════
# 3. FIXTURES — pytest's superpower
# ══════════════════════════════════════════════════════════════
# A fixture is a function that provides a value (or setup/teardown)
# to tests that declare it as a parameter.
# JS analogy: like Jest's beforeEach, but with dependency injection.

# SCOPE controls how often the fixture runs:
#   function  → runs for EVERY test (default) — like beforeEach
#   class     → runs once per test class
#   module    → runs once per file
#   session   → runs once for the entire test suite — like beforeAll

@pytest.fixture
def sample_user():
    """Provide a sample user dict for tests."""
    return {
        "id": 1,
        "name": "Alice",
        "email": "alice@example.com",
        "age": 30,
    }

@pytest.fixture
def user_list():
    """Provide a list of sample users."""
    return [
        {"id": 1, "name": "Alice", "age": 30},
        {"id": 2, "name": "Bob",   "age": 25},
        {"id": 3, "name": "Charlie", "age": 35},
    ]

# Use fixtures by naming them as function parameters:
def test_user_has_name(sample_user):
    assert "name" in sample_user
    assert sample_user["name"] == "Alice"

def test_user_is_adult(sample_user):
    assert sample_user["age"] >= 18

def test_user_list_count(user_list):
    assert len(user_list) == 3

# Fixtures can use other fixtures (dependency injection!):
@pytest.fixture
def adult_users(user_list):
    return [u for u in user_list if u["age"] >= 18]

def test_all_adults(adult_users):
    assert all(u["age"] >= 18 for u in adult_users)


# ══════════════════════════════════════════════════════════════
# 4. FIXTURE WITH SETUP AND TEARDOWN (yield)
# ══════════════════════════════════════════════════════════════
import sqlite3
import tempfile
import os

@pytest.fixture
def temp_db():
    """Create a temporary SQLite DB, yield it, then clean up."""
    # Setup:
    db_file = tempfile.mktemp(suffix=".db")
    conn = sqlite3.connect(db_file)
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")
    conn.commit()

    yield conn   # test runs here, receives conn as the fixture value

    # Teardown (always runs, even if test fails):
    conn.close()
    os.remove(db_file)

def test_insert_user(temp_db):
    temp_db.execute("INSERT INTO users (name) VALUES (?)", ("Alice",))
    temp_db.commit()
    row = temp_db.execute("SELECT name FROM users").fetchone()
    assert row[0] == "Alice"

def test_empty_db(temp_db):
    rows = temp_db.execute("SELECT * FROM users").fetchall()
    assert rows == []


# ══════════════════════════════════════════════════════════════
# 5. PARAMETRIZE — data-driven tests (like Jest's test.each)
# ══════════════════════════════════════════════════════════════

@pytest.mark.parametrize("a, b, expected", [
    (1, 2, 3),
    (0, 0, 0),
    (-1, 1, 0),
    (100, -50, 50),
    (1.5, 2.5, 4.0),
])
def test_add_parametrized(a, b, expected):
    assert add(a, b) == expected   # runs 5 separate tests

@pytest.mark.parametrize("text, expected", [
    ("hello", "HELLO"),
    ("Python", "PYTHON"),
    ("", ""),
    ("123", "123"),
    ("Hello World", "HELLO WORLD"),
])
def test_upper(text, expected):
    assert text.upper() == expected

# You can also parametrize with pytest.param for IDs and marks:
@pytest.mark.parametrize("value, is_truthy", [
    pytest.param(1,     True,  id="one"),
    pytest.param(0,     False, id="zero"),
    pytest.param("hi",  True,  id="non-empty-string"),
    pytest.param("",    False, id="empty-string"),
    pytest.param([],    False, id="empty-list"),
    pytest.param([1],   True,  id="non-empty-list"),
])
def test_truthiness(value, is_truthy):
    assert bool(value) == is_truthy


# ══════════════════════════════════════════════════════════════
# 6. MOCKING — replace external dependencies
# ══════════════════════════════════════════════════════════════
from unittest.mock import patch, MagicMock

def get_user_from_api(user_id: int) -> dict:
    """Would normally call an HTTP API."""
    import httpx
    response = httpx.get(f"https://api.example.com/users/{user_id}")
    return response.json()

def format_user(user_id: int) -> str:
    user = get_user_from_api(user_id)
    return f"{user['name']} ({user['email']})"

# Mock the external call so tests don't hit the network:
def test_format_user(mocker):    # requires pytest-mock: uv add --dev pytest-mock
    mock_user = {"name": "Alice", "email": "alice@example.com"}

    mocker.patch(
        "phase_03_tooling.03_pytest.get_user_from_api",  # patch the function in this module
        return_value=mock_user
    )

    result = format_user(1)
    assert result == "Alice (alice@example.com)"

# Without pytest-mock, use unittest.mock.patch:
def test_format_user_stdlib():
    mock_user = {"name": "Alice", "email": "alice@example.com"}

    with patch(__name__ + ".get_user_from_api", return_value=mock_user):
        result = format_user(1)
        assert result == "Alice (alice@example.com)"


# ══════════════════════════════════════════════════════════════
# 7. MARKS — skip, xfail, custom markers
# ══════════════════════════════════════════════════════════════

@pytest.mark.skip(reason="not implemented yet")
def test_future_feature():
    assert False   # never runs

@pytest.mark.xfail(reason="known bug — fix in next sprint")
def test_known_bug():
    assert 1 == 2   # fails but marked as expected failure

@pytest.mark.skipif(
    os.name == "nt",
    reason="Unix-only test"
)
def test_unix_only():
    assert os.path.sep == "/"


# ══════════════════════════════════════════════════════════════
# 8. CONFTEST.PY — shared fixtures across files
# ══════════════════════════════════════════════════════════════
# Create tests/conftest.py — pytest loads it automatically.
# Fixtures defined there are available to ALL test files in that directory.
# No import needed — pytest discovers them via the conftest.py file.

CONFTEST_EXAMPLE = '''
# tests/conftest.py

import pytest
from myapp.config import Settings
from myapp.database import create_engine, Base

@pytest.fixture(scope="session")
def settings():
    """Test settings — uses test DB."""
    return Settings(
        database_url="sqlite:///./test.db",
        debug=True,
        secret_key="test-secret",
    )

@pytest.fixture(scope="session")
def engine(settings):
    """Create DB engine once per test session."""
    engine = create_engine(settings.database_url)
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)

@pytest.fixture
def db_session(engine):
    """Provide a rolled-back DB session per test."""
    from sqlalchemy.orm import sessionmaker
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.rollback()
    session.close()
'''

# ══════════════════════════════════════════════════════════════
# 9. ASYNC TESTS (preview of Phase 4)
# ══════════════════════════════════════════════════════════════
# With pytest-asyncio: uv add --dev pytest-asyncio
# Add to pyproject.toml: asyncio_mode = "auto"

ASYNC_TEST_EXAMPLE = '''
import pytest
import httpx

@pytest.mark.asyncio
async def test_async_api():
    async with httpx.AsyncClient() as client:
        response = await client.get("https://httpbin.org/json")
    assert response.status_code == 200
    assert "slideshow" in response.json()
'''
