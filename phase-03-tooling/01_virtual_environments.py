# ============================================================
# PHASE 3 — LESSON 1: Virtual Environments & Package Management
# ============================================================
# JS analogy:
#   venv       = node_modules (per-project isolation)
#   uv         = pnpm  (fast, modern, replaces pip + venv + pyenv)
#   pip        = npm   (old standard, still works)
#   pyproject.toml = package.json
#   requirements.txt = package-lock.json (but less structured)
# ============================================================


# ══════════════════════════════════════════════════════════════
# TOOL 1: venv — Python's built-in virtual environment
# ══════════════════════════════════════════════════════════════
# Run these in your terminal (not Python):
#
# Create a virtual environment:
#   python -m venv .venv
#
# Activate it:
#   Windows:   .venv\Scripts\activate
#   Mac/Linux: source .venv/bin/activate
#
# Your prompt changes to: (.venv) >
# All pip installs now go into .venv/, not your global Python.
#
# Install packages:
#   pip install fastapi httpx pytest ruff
#
# Save current dependencies:
#   pip freeze > requirements.txt
#
# Install from requirements.txt (e.g. after cloning a project):
#   pip install -r requirements.txt
#
# Deactivate:
#   deactivate
#
# WHY virtual environments?
# Without one, ALL projects share the same global Python packages.
# Project A needs requests==2.28, Project B needs requests==2.31 → conflict.
# venv gives each project its own isolated package directory.


# ══════════════════════════════════════════════════════════════
# TOOL 2: uv — Modern, Fast Package Manager (RECOMMENDED)
# ══════════════════════════════════════════════════════════════
# Install uv (one-time, globally):
#   Windows: powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
#   Mac/Linux: curl -LsSf https://astral.sh/uv/install.sh | sh
#
# ── Starting a new project ──────────────────────────────────
#   uv init my-project          # creates project + pyproject.toml
#   cd my-project
#   uv add fastapi              # installs + adds to pyproject.toml
#   uv add --dev pytest ruff    # dev-only dependencies
#   uv run python main.py       # runs in the venv automatically
#   uv run pytest               # run tests without manually activating venv
#
# ── On an existing project (after git clone) ────────────────
#   uv sync                     # installs all dependencies from pyproject.toml
#
# ── Upgrade / remove ────────────────────────────────────────
#   uv add fastapi==0.111.0     # specific version
#   uv remove fastapi           # remove package
#   uv lock                     # update uv.lock (like npm install)
#
# WHY uv over pip?
# - 10-100x faster than pip
# - Automatically creates and manages .venv (no separate venv step)
# - uv.lock file = reproducible installs (like package-lock.json)
# - Manages Python versions too (like pyenv, so you don't need pyenv)


# ══════════════════════════════════════════════════════════════
# TOOL 3: pyproject.toml — Python's package.json
# ══════════════════════════════════════════════════════════════
# This is the modern standard (PEP 517/518).
# Old projects use setup.py or setup.cfg — you'll see these but use pyproject.toml.

PYPROJECT_TOML_EXAMPLE = """
[project]
name = "my-app"
version = "0.1.0"
description = "My Python application"
requires-python = ">=3.12"
dependencies = [
    "fastapi>=0.111.0",
    "uvicorn[standard]>=0.29.0",
    "pydantic>=2.7.0",
    "httpx>=0.27.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.23.0",
    "ruff>=0.4.0",
    "mypy>=1.10.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "UP"]   # errors, pyflakes, isort, pyupgrade

[tool.mypy]
python_version = "3.12"
strict = true

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"
"""

# Comparison with package.json:
#
# package.json:
# {
#   "name": "my-app",
#   "version": "0.1.0",
#   "dependencies": { "express": "^4.18.2" },
#   "devDependencies": { "jest": "^29.0.0" },
#   "scripts": { "test": "jest", "start": "node index.js" }
# }
#
# pyproject.toml is equivalent — scripts → uv run commands


# ══════════════════════════════════════════════════════════════
# UNDERSTANDING DEPENDENCY VERSIONS
# ══════════════════════════════════════════════════════════════
# Same as npm semver, just different notation:
#
# fastapi>=0.111.0      = any version >= 0.111.0     (npm: ">=0.111.0")
# fastapi==0.111.0      = exactly 0.111.0            (npm: "0.111.0")
# fastapi~=0.111.0      = >=0.111.0, <0.112.0        (npm: "~0.111.0")
# fastapi>=0.111,<1.0   = range                      (npm: ">=0.111 <1.0")


# ══════════════════════════════════════════════════════════════
# HANDS-ON: Set up this project with uv
# ══════════════════════════════════════════════════════════════
# Run these commands in your terminal to set up Phase 3:
#
# 1. Install uv (if not already installed)
# 2. Navigate to phase-03-tooling/project/
# 3. Run: uv init url-shortener-v2
# 4. Run: cd url-shortener-v2
# 5. Run: uv add pydantic python-dotenv
# 6. Run: uv add --dev pytest ruff mypy
# 7. Open pyproject.toml and compare to the example above
# 8. Run: uv run python -c "import pydantic; print(pydantic.__version__)"

print("Read this file — it's documentation, not runnable code (except this line).")
print("Open a terminal and follow the hands-on steps at the bottom.")
