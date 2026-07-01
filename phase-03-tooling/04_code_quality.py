# ============================================================
# PHASE 3 — LESSON 4: Code Quality — ruff & mypy
# ============================================================
# JS analogy:
#   ruff  ≈  ESLint + Prettier combined (but 100x faster)
#   mypy  ≈  TypeScript compiler type checking (tsc --noEmit)
#
# These tools run on your CODE — they don't change behaviour,
# they just catch mistakes and enforce style automatically.


# ══════════════════════════════════════════════════════════════
# TOOL 1: ruff — linter + formatter
# ══════════════════════════════════════════════════════════════
# Install: uv add --dev ruff
#
# Commands:
#   ruff check .          ← lint everything (find issues)
#   ruff check . --fix    ← auto-fix what it can
#   ruff format .         ← format (like Prettier)
#   ruff format . --check ← check formatting without changing files (for CI)
#
# ruff replaces ALL of these older tools:
#   flake8  (linting)
#   isort   (import sorting)
#   black   (formatting)
#   pyupgrade (modernize syntax)
#
# Configure in pyproject.toml:
RUFF_CONFIG_EXAMPLE = """
[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
# E = PEP8 errors, F = pyflakes, I = isort, UP = pyupgrade, B = bugbear
select = ["E", "F", "I", "UP", "B"]
ignore = ["E501"]   # ignore line-too-long (already handled by formatter)

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S101"]   # allow `assert` in tests

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
"""

# ── What ruff catches: ──────────────────────────────────────
# (read these as examples of bad code ruff would flag)

# F401: unused import
# import os  ← flagged if os is never used

# F811: redefined variable
# x = 1
# x = 2  ← flagged if first x is never used

# E711: comparison to None (should use `is`)
# if x == None:  ← ruff suggests: if x is None:

# UP007: use X | Y instead of Union[X, Y]
# from typing import Union
# def fn(x: Union[str, int]): ...  ← ruff suggests: x: str | int

# I001: imports not sorted correctly
# import sys
# import os  ← ruff reorders: import os / import sys

# B006: mutable argument default (Phase 2 bug!)
# def fn(lst=[]):  ← ruff flags this


# ══════════════════════════════════════════════════════════════
# TOOL 2: mypy — static type checker
# ══════════════════════════════════════════════════════════════
# Install: uv add --dev mypy
# Run: uv run mypy src/
#
# mypy reads your type hints and catches type errors WITHOUT
# running the code. Like TypeScript's tsc but for Python.
#
# Configure in pyproject.toml:
MYPY_CONFIG_EXAMPLE = """
[tool.mypy]
python_version = "3.12"
strict = true          # enables all strict checks — recommended
ignore_missing_imports = true   # for third-party libs without stubs
"""

# ── What mypy catches: ──────────────────────────────────────

# Example 1: passing wrong type
def greet(name: str) -> str:
    return f"Hello {name}"

# mypy would flag this at dev time:
# greet(42)   ← error: Argument 1 has incompatible type "int"; expected "str"

# Example 2: function that might return None
def find_user(user_id: int) -> dict | None:
    if user_id == 1:
        return {"name": "Alice"}
    return None

user = find_user(1)
# Without None check, mypy warns:
# print(user["name"])   ← error: Item "None" of "dict | None" has no attribute "__getitem__"

# Fix:
if user is not None:
    print(user["name"])   # ✅ mypy is happy

# Example 3: incompatible return type
def calculate(x: int, y: int) -> int:
    return x / y   # ← mypy error! / always returns float, not int
    # Fix: return x // y  or annotate -> float


# ══════════════════════════════════════════════════════════════
# PRE-COMMIT HOOKS — run tools automatically before every commit
# ══════════════════════════════════════════════════════════════
# Install: uv add --dev pre-commit
# Setup:   uv run pre-commit install   ← runs once per repo clone
# Manual:  uv run pre-commit run --all-files
#
# Create .pre-commit-config.yaml in project root:
PRE_COMMIT_EXAMPLE = """
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.4.4
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.10.0
    hooks:
      - id: mypy
        additional_dependencies: [pydantic, fastapi]
"""
# Now every `git commit` automatically lints and formats first.
# If ruff finds issues it can't auto-fix, the commit is blocked.


# ══════════════════════════════════════════════════════════════
# PRACTICAL: FIX THESE ISSUES (ruff would flag all of them)
# ══════════════════════════════════════════════════════════════

# Issue 1: imports not sorted (ruff --fix will reorder)
import sys
import os         # should come before sys alphabetically
from typing import List, Optional   # should use list, str | None in 3.12

# Issue 2: old-style type hints (UP006, UP007)
def old_style(names: List[str], count: Optional[int] = None) -> List[str]:
    return names[:count]

# ruff --fix rewrites to:
def new_style(names: list[str], count: int | None = None) -> list[str]:
    return names[:count]

# Issue 3: unused variable
unused_var = 42    # F841: local variable 'unused_var' is assigned but never used

# Issue 4: == None (E711)
def check(x):
    if x == None:  # should be: if x is None:
        return True
    return False


# ══════════════════════════════════════════════════════════════
# RECOMMENDED CI/CD PIPELINE (GitHub Actions pattern)
# ══════════════════════════════════════════════════════════════
CI_EXAMPLE = """
# .github/workflows/ci.yml
name: CI
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v1
      - run: uv sync
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run mypy src/
      - run: uv run pytest --tb=short -q
"""

print("This file documents code quality tools.")
print("Run: uv run ruff check . --fix && uv run ruff format .")
