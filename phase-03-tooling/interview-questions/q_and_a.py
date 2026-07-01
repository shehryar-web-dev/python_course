# ============================================================
# PHASE 3 — Interview Questions & Answers
# ============================================================


# ── Q1: requirements.txt vs pyproject.toml — what's the difference? ──

# ANSWER:
# requirements.txt — old format, just a flat list of pinned packages.
# No metadata about the project itself, no dev vs prod split,
# no build instructions. Still widely used in data science / legacy.

# Example requirements.txt:
# fastapi==0.111.0
# uvicorn==0.29.0
# pydantic==2.7.0

# pyproject.toml — modern standard (PEP 517/518). Contains:
# - Project metadata (name, version, Python version requirement)
# - Runtime dependencies vs dev-only dependencies
# - Build system config
# - Tool configs (ruff, mypy, pytest) — all in ONE file
# - Abstract version constraints (>=) vs pinned (==)

# uv.lock vs requirements.txt:
# uv.lock (or pip.lock) = pinned EXACT versions = reproducible = commit this
# pyproject.toml        = abstract constraints = what you specify
# requirements.txt      = often used as a frozen lockfile too (pip freeze)

# Rule: use pyproject.toml for new projects. Use requirements.txt only
# when a legacy tool or deployment platform requires it.


# ── Q2: How do pytest fixtures work? What does scope control? ──

# ANSWER:
# A fixture is a function marked @pytest.fixture that:
# 1. pytest calls automatically when a test declares it as a parameter
# 2. Can set up resources before the test and tear them down after
# 3. Can be shared across tests via scope

import pytest

@pytest.fixture
def my_data():
    print("\n[setup]")
    yield [1, 2, 3]   # test receives this value
    print("[teardown]")  # always runs

def test_uses_fixture(my_data):
    assert len(my_data) == 3

# SCOPE controls HOW OFTEN setup/teardown runs:
# scope="function"  → default — runs for EVERY test (like beforeEach)
# scope="class"     → runs once per test class
# scope="module"    → runs once per test FILE
# scope="session"   → runs once for the ENTIRE test run (like beforeAll)

# Use "session" for expensive setup: DB connection, loading ML model
# Use "function" for anything that changes state between tests

@pytest.fixture(scope="session")
def expensive_resource():
    print("\n[expensive setup — once per test run]")
    yield {"connection": "live"}
    print("[expensive teardown]")


# ── Q3: What is __init__.py? When can you omit it? ───────────

# ANSWER:
# __init__.py marks a directory as a Python "package" — enabling imports.
# Can be empty (just mark the package) or can re-export names.

# Without __init__.py:
#   from myapp.services.auth import AuthService   # direct path import works
#   from myapp.services import AuthService        # FAILS if no __init__.py

# With __init__.py in myapp/services/:
#   # services/__init__.py:  from .auth import AuthService
#   from myapp.services import AuthService        # short import works

# Python 3.3+ "namespace packages" (PEP 420):
# A directory WITHOUT __init__.py can STILL be imported as a namespace package.
# This allows packages to be split across multiple directories (rare use case).
# For normal projects: ALWAYS add __init__.py for clarity.

# __init__.py runs when the package is first imported.
# Use it to: expose public API, set __version__, do initialization.

# Example: myapp/__init__.py
INIT_EXAMPLE = '''
from .config import settings
from .main import create_app

__version__ = "1.0.0"
__all__ = ["settings", "create_app"]
'''


# ── Q4: How would you mock an external API call in pytest? ───

# ANSWER:
# Two approaches: unittest.mock.patch (stdlib) or pytest-mock's mocker fixture

from unittest.mock import patch, MagicMock

def fetch_user(user_id: int) -> dict:
    import httpx
    response = httpx.get(f"https://api.example.com/users/{user_id}")
    response.raise_for_status()
    return response.json()

# APPROACH 1: unittest.mock.patch (context manager)
def test_fetch_user_stdlib():
    mock_response = MagicMock()
    mock_response.json.return_value = {"id": 1, "name": "Alice"}
    mock_response.raise_for_status.return_value = None

    with patch("httpx.get", return_value=mock_response):
        result = fetch_user(1)

    assert result["name"] == "Alice"

# APPROACH 2: pytest-mock (cleaner, preferred)
def test_fetch_user_mocker(mocker):
    mock_response = mocker.MagicMock()
    mock_response.json.return_value = {"id": 1, "name": "Alice"}

    mocker.patch("httpx.get", return_value=mock_response)

    result = fetch_user(1)
    assert result["name"] == "Alice"

# IMPORTANT: patch the name where it's USED, not where it's DEFINED.
# If your_module.py does `import httpx` and calls `httpx.get()`,
# patch "your_module.httpx.get" or "httpx.get" depending on import style.


# ── Q5: What is ruff and what does it replace? ───────────────

# ANSWER:
# ruff is an ultra-fast Python linter + formatter written in Rust.
# It replaces:
#   flake8  (PEP8 linting)
#   isort   (import sorting)
#   black   (code formatting)
#   pyupgrade (modernize syntax, e.g. Optional[str] → str | None)
#   pyflakes (unused imports, undefined names)
#   mccabe  (complexity checker)
#
# Why ruff? 10-100x faster than the tools it replaces.
# One config in pyproject.toml instead of separate configs per tool.
# Two commands replace many:
#   ruff check . --fix    (lint + auto-fix)
#   ruff format .          (format like black)

print("ruff check . --fix && ruff format .")


# ── Q6: venv vs virtualenv vs uv — what's the difference? ───

# ANSWER:
# venv       → built into Python 3.3+ (python -m venv). Simple, no extras.
# virtualenv → third-party, older, more features than venv. Pre-3.3 standard.
# uv         → modern, Rust-based. Creates venvs + manages packages + Python versions.
#              10-100x faster than pip. The recommended choice for new projects.
#
# For you: just use uv. Forget virtualenv. Use venv only when uv isn't available.


# ── Q7: What is the difference between logging levels? ───────

# ANSWER:
import logging

# DEBUG    → dev troubleshooting: "Entering function, x=42"
# INFO     → normal operations: "Server started", "User logged in"
# WARNING  → unexpected but non-breaking: "Falling back to default"
# ERROR    → failure, but app continues: "DB query failed, returning 500"
# CRITICAL → app may not recover: "Out of memory, shutting down"
#
# Use logging.getLogger(__name__) — never the root logger directly.
# Set level based on environment:
#   DEBUG in development
#   INFO in staging
#   WARNING in production (less noise)

logger = logging.getLogger(__name__)
# logger.setLevel(logging.DEBUG)  # uncomment to see output
logger.info("This would normally be visible")
logger.debug("This would only show in DEBUG mode")


# ── Q8: conftest.py — what is it and how does pytest find it? ──

# ANSWER:
# conftest.py is a special pytest file for shared fixtures and plugins.
# pytest discovers it automatically — no import needed in test files.
# It applies to ALL tests in its directory and subdirectories.
#
# You can have MULTIPLE conftest.py files in nested directories.
# pytest searches up the directory tree from the test file.
#
# Common use: DB fixtures, test settings, HTTP clients shared across tests.
# Scope it correctly: session-scoped fixtures live in the root conftest.py.

CONFTEST_LOCATION = """
tests/
├── conftest.py          ← session/module fixtures (DB, settings)
├── test_users.py
└── integration/
    ├── conftest.py      ← integration-specific fixtures
    └── test_api.py
"""
print(CONFTEST_LOCATION)
