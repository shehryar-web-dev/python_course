# ============================================================
# PHASE 3 — LESSON 2: Professional Project Structure
# ============================================================
# JS analogy: this is like setting up an Express or NestJS project
# with a proper folder layout that teams agree on.


# ══════════════════════════════════════════════════════════════
# THE STANDARD PYTHON PROJECT LAYOUT (src layout)
# ══════════════════════════════════════════════════════════════
#
# my-app/
# ├── src/
# │   └── myapp/
# │       ├── __init__.py          ← makes this a package
# │       ├── main.py              ← app entry point
# │       ├── config.py            ← settings / env vars
# │       ├── models/
# │       │   ├── __init__.py
# │       │   └── user.py
# │       ├── services/
# │       │   ├── __init__.py
# │       │   └── user_service.py
# │       ├── api/
# │       │   ├── __init__.py
# │       │   ├── routes/
# │       │   │   └── users.py
# │       │   └── dependencies.py
# │       └── utils/
# │           ├── __init__.py
# │           └── helpers.py
# ├── tests/
# │   ├── __init__.py
# │   ├── conftest.py              ← pytest shared fixtures (like Jest's setup)
# │   ├── test_models/
# │   │   └── test_user.py
# │   └── test_services/
# │       └── test_user_service.py
# ├── .env                         ← secrets (never commit this)
# ├── .env.example                 ← example env vars (commit this)
# ├── .gitignore
# ├── pyproject.toml
# └── uv.lock
#
# JS comparison:
#   src/myapp/     ≈  src/ in a NestJS or Express project
#   models/        ≈  entities/ or models/ in NestJS
#   services/      ≈  services/ in NestJS
#   api/routes/    ≈  controllers/ or routes/
#   tests/         ≈  __tests__/ or *.spec.ts


# ══════════════════════════════════════════════════════════════
# __init__.py — WHAT IT DOES
# ══════════════════════════════════════════════════════════════
# Makes a directory a Python "package" — enabling imports from it.
# Can be empty, or can re-export names to simplify imports.

# Example: src/myapp/models/__init__.py
# -----------------------------------------
# from .user import User
# from .product import Product
# from .order import Order
#
# __all__ = ["User", "Product", "Order"]   # controls `from models import *`
#
# Now callers can write:
#   from myapp.models import User   ← short import
# Instead of:
#   from myapp.models.user import User  ← full path
#
# Python 3.3+: Namespace packages — __init__.py is OPTIONAL.
# But add it anyway for clarity and to control public API.


# ══════════════════════════════════════════════════════════════
# CONFIGURATION: THE PYTHONIC WAY
# ══════════════════════════════════════════════════════════════
# Use pydantic-settings for typed, validated configuration.
# JS comparison: like using zod to validate process.env

# src/myapp/config.py
CONFIG_EXAMPLE = '''
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Field names map directly to env var names (uppercase by default)
    app_name: str = "My App"
    debug: bool = False
    database_url: str
    redis_url: str = "redis://localhost:6379"
    secret_key: str
    api_key: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",          # load from .env file
        env_file_encoding="utf-8",
        case_sensitive=False,     # DATABASE_URL or database_url — both work
    )

# Singleton pattern — create once, import everywhere
settings = Settings()
'''

# .env file:
ENV_EXAMPLE = """
APP_NAME=My Application
DEBUG=true
DATABASE_URL=postgresql://user:pass@localhost:5432/mydb
SECRET_KEY=super-secret-key-change-in-production
"""

# Usage:
# from myapp.config import settings
# print(settings.database_url)    # "postgresql://..."
# print(settings.debug)           # True (auto-parsed from "true")


# ══════════════════════════════════════════════════════════════
# IMPORTS: ABSOLUTE VS RELATIVE
# ══════════════════════════════════════════════════════════════

# In src/myapp/services/user_service.py:

# Absolute imports (PREFERRED — explicit, works from anywhere):
# from myapp.models.user import User
# from myapp.config import settings

# Relative imports (shorter, but fragile if you move files):
# from ..models.user import User    # go up 1 level to myapp/, then into models/
# from ..config import settings

# Rule: always use absolute imports for top-level packages.
#       Relative imports are OK within a tightly coupled subpackage.


# ══════════════════════════════════════════════════════════════
# .GITIGNORE FOR PYTHON PROJECTS
# ══════════════════════════════════════════════════════════════
GITIGNORE_EXAMPLE = """
# Virtual environment
.venv/
venv/
env/

# Python cache
__pycache__/
*.py[cod]
*.so
*.egg-info/
dist/
build/

# Environment variables (secrets!)
.env
.env.local
.env.production

# uv
uv.lock   # some teams commit this for reproducibility, some don't

# IDE
.vscode/
.idea/
*.swp

# Testing
.pytest_cache/
.coverage
htmlcov/

# Type checking
.mypy_cache/
"""


# ══════════════════════════════════════════════════════════════
# PRACTICAL EXAMPLE: READING CONFIG
# ══════════════════════════════════════════════════════════════
import os

# Simple approach with os.environ (no pydantic-settings needed for small scripts)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./dev.db")
DEBUG = os.getenv("DEBUG", "false").lower() == "true"
PORT = int(os.getenv("PORT", "8000"))

print(f"Database: {DATABASE_URL}")
print(f"Debug: {DEBUG}")
print(f"Port: {PORT}")

# With python-dotenv (loads .env file automatically):
# from dotenv import load_dotenv
# load_dotenv()   # loads .env before reading os.environ
# DATABASE_URL = os.getenv("DATABASE_URL")

print("\nRead this file for project structure conventions.")
print("The code at the bottom demonstrates simple config reading.")
