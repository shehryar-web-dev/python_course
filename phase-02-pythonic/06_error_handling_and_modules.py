# ============================================================
# PHASE 2 — LESSON 6: Error Handling & Modules
# ============================================================


# ══════════════════════════════════════════════════════════════
# PART A — ERROR HANDLING
# ══════════════════════════════════════════════════════════════

# ── 1. TRY / EXCEPT / ELSE / FINALLY ────────────────────────
# JS:   try { } catch(e) { } finally { }
# PY:   try: / except: / else: / finally:
#
# KEY DIFFERENCE: Python has an `else` clause — runs when NO exception occurred

def divide(a, b):
    try:
        result = a / b
    except ZeroDivisionError as e:
        print(f"Math error: {e}")
        return None
    except TypeError as e:
        print(f"Type error: {e}")
        return None
    else:
        print(f"Success: {a} / {b} = {result}")  # only runs if no exception
        return result
    finally:
        print("divide() completed")   # always runs

divide(10, 2)
divide(10, 0)
divide(10, "x")


# ── 2. CATCH MULTIPLE EXCEPTIONS ────────────────────────────
def parse_config(data):
    try:
        value = int(data["port"])
        result = 100 / value
        return result
    except (KeyError, ValueError) as e:   # catch multiple types
        print(f"Config error: {type(e).__name__}: {e}")
    except ZeroDivisionError:
        print("Port cannot be 0")
    except Exception as e:               # catch-all (use sparingly)
        print(f"Unexpected error: {e}")
        raise   # re-raise the same exception — log but don't swallow

parse_config({"port": "8080"})
parse_config({})               # KeyError
parse_config({"port": "abc"})  # ValueError


# ── 3. RAISING EXCEPTIONS ────────────────────────────────────
# JS:  throw new Error("message")
# PY:  raise ValueError("message")
# Python exceptions are classes — raise an INSTANCE or a CLASS

def validate_age(age):
    if not isinstance(age, int):
        raise TypeError(f"Expected int, got {type(age).__name__}")
    if age < 0:
        raise ValueError(f"Age cannot be negative, got {age}")
    if age > 150:
        raise ValueError(f"Age {age} seems unrealistic")
    return age

try:
    validate_age(-5)
except ValueError as e:
    print(f"Validation failed: {e}")

# Raise from — chain exceptions (preserve original traceback)
def load_config(path):
    try:
        with open(path) as f:
            import json
            return json.load(f)
    except FileNotFoundError as e:
        raise RuntimeError(f"Config file '{path}' not found") from e


# ── 4. CUSTOM EXCEPTIONS ─────────────────────────────────────
# Create a hierarchy for your application's errors

class AppError(Exception):
    """Base exception for this application."""
    pass

class ValidationError(AppError):
    """Raised when input data fails validation."""
    def __init__(self, field: str, message: str):
        self.field = field
        self.message = message
        super().__init__(f"Validation failed for '{field}': {message}")

class NotFoundError(AppError):
    """Raised when a resource is not found."""
    def __init__(self, resource: str, id: int):
        super().__init__(f"{resource} with id={id} not found")

class DatabaseError(AppError):
    """Raised on database failures."""
    pass

# Usage:
def get_user(user_id: int):
    if user_id <= 0:
        raise ValidationError("user_id", "must be positive")
    if user_id > 100:
        raise NotFoundError("User", user_id)
    return {"id": user_id, "name": "Alice"}

for uid in [5, -1, 999]:
    try:
        user = get_user(uid)
        print(f"Found: {user}")
    except ValidationError as e:
        print(f"Bad input — field '{e.field}': {e.message}")
    except NotFoundError as e:
        print(f"Not found: {e}")
    except AppError as e:
        print(f"App error: {e}")   # catches any AppError subclass


# ══════════════════════════════════════════════════════════════
# PART B — MODULES & IMPORTS
# ══════════════════════════════════════════════════════════════

# ── 5. IMPORT STYLES ─────────────────────────────────────────
import os                          # import module
import os.path                     # import submodule
from os import getcwd, listdir     # import specific names
from os.path import join, exists   # from submodule
import json as j                   # alias
from typing import Optional as Opt # alias from submodule

print(os.getcwd())
print(getcwd())                    # same — different import style

# Avoid: from module import *  (pollutes namespace, hides where names come from)


# ── 6. __NAME__ == "__MAIN__" ────────────────────────────────
# This is Python's entry point guard.
# JS equivalent: none needed (Node's require vs top-level module)

# When Python runs a file directly:   __name__ == "__main__"
# When it's imported by another file: __name__ == the module's name

# Put code you only want to run when executed directly here:
if __name__ == "__main__":
    # This block does NOT run when this file is imported
    print("Running as script!")
    result = divide(10, 3)
    print(f"Result: {result}")


# ── 7. RELATIVE VS ABSOLUTE IMPORTS ──────────────────────────
# In a package structure:
#
# myapp/
# ├── __init__.py
# ├── main.py
# ├── models/
# │   ├── __init__.py
# │   └── user.py
# └── services/
#     ├── __init__.py
#     └── auth.py
#
# In auth.py:
#   from myapp.models.user import User    # absolute — works everywhere
#   from ..models.user import User        # relative — shorter but fragile
#
# Prefer absolute imports for clarity.


# ── 8. __INIT__.PY — PACKAGE ENTRY POINT ─────────────────────
# An __init__.py makes a directory into a Python package.
# You can re-export names from it to simplify imports.
#
# myapp/models/__init__.py:
#   from .user import User
#   from .product import Product
#
# Now callers can write:
#   from myapp.models import User, Product
# Instead of:
#   from myapp.models.user import User
#   from myapp.models.product import Product


# ── 9. TYPE HINTS (COMPLETE REFERENCE) ───────────────────────
from typing import Union, Callable, Any

# Basic types
def greet(name: str) -> str:
    return f"Hello {name}"

# Optional — value OR None
def find(id: int) -> dict | None:    # Python 3.10+ preferred
    return None

# Union — one of several types
def process(data: str | bytes | list) -> None:
    pass

# Callable — function types
def apply(fn: Callable[[int, int], int], a: int, b: int) -> int:
    return fn(a, b)

# Any — opt out of type checking (use sparingly)
def dynamic(x: Any) -> Any:
    return x

# TypeVar — generic functions
from typing import TypeVar
T = TypeVar("T")

def first(items: list[T]) -> T | None:
    return items[0] if items else None

# In production, run: mypy yourfile.py
# It will catch type errors at development time
