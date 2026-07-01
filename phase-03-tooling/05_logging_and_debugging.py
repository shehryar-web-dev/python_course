# ============================================================
# PHASE 3 — LESSON 5: Logging & Debugging
# ============================================================
# JS analogy:
#   logging module ≈ winston / pino (structured logging)
#   pdb / breakpoint() ≈ Node.js debugger / VS Code debugger
#   loguru ≈ pino with built-in pretty-printing


# ══════════════════════════════════════════════════════════════
# PART A — LOGGING
# ══════════════════════════════════════════════════════════════

import logging

# ── Why not print()? ────────────────────────────────────────
# print()       → no level, no timestamp, no file/line, hard to filter
# logging       → levels (DEBUG/INFO/WARNING/ERROR/CRITICAL), timestamps,
#                 configurable output, can write to files, filterable

# ── Log Levels (low → high severity) ────────────────────────
# DEBUG    → detailed dev info (variable values, function calls)
# INFO     → normal operational events ("Server started", "User logged in")
# WARNING  → something unexpected but not breaking ("Config missing, using default")
# ERROR    → something failed ("Database query failed")
# CRITICAL → application cannot continue ("Out of disk space")


# ── Basic Setup ──────────────────────────────────────────────

# Configure once at the top of your entry point (main.py):
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

# Get a named logger — ALWAYS use __name__ (gives you module.submodule names)
logger = logging.getLogger(__name__)

logger.debug("This is debug — detailed dev info")
logger.info("Server started on port 8000")
logger.warning("Rate limit 80% reached for user alice@example.com")
logger.error("Database connection failed: timeout after 30s")
logger.critical("Disk space critically low — 98% used")

# Exception logging — includes traceback automatically
try:
    result = 1 / 0
except ZeroDivisionError:
    logger.exception("Unexpected error in calculation")   # logs ERROR + traceback


# ── Logger Hierarchy ─────────────────────────────────────────
# Loggers form a tree: "myapp.services.auth" → "myapp.services" → "myapp" → root
# Level filters propagate UP the tree (child inherits parent's level if not set)

root_logger  = logging.getLogger()               # root logger
app_logger   = logging.getLogger("myapp")        # app logger
auth_logger  = logging.getLogger("myapp.auth")   # sub-logger
db_logger    = logging.getLogger("myapp.db")     # sub-logger

# Set different levels per sub-system:
# logging.getLogger("myapp.db").setLevel(logging.WARNING)  # suppress DB debug noise


# ── Production Setup with Handlers ──────────────────────────

def setup_logging(level: str = "INFO", log_file: str | None = None):
    """Configure logging for production use."""
    fmt = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    handlers: list[logging.Handler] = [logging.StreamHandler()]  # console

    if log_file:
        handlers.append(logging.FileHandler(log_file))

    logging.basicConfig(level=level, format=fmt, handlers=handlers, force=True)

# setup_logging(level="WARNING", log_file="app.log")


# ── Structured Logging Context ───────────────────────────────
# Add context to logs using extra= or LoggerAdapter

class RequestLogger:
    """Logger that always includes request_id in every log."""
    def __init__(self, request_id: str):
        self._logger = logging.LoggerAdapter(
            logging.getLogger(__name__),
            extra={"request_id": request_id},
        )

    def info(self, msg):
        self._logger.info(f"[{self._logger.extra['request_id']}] {msg}")


req_log = RequestLogger("req-abc123")
req_log.info("Processing payment")
req_log.info("Payment successful")


# ── loguru — drop-in, more ergonomic (recommended for new projects) ──
# Install: uv add loguru
LOGURU_EXAMPLE = '''
from loguru import logger

# Zero config — just import and use:
logger.debug("Debug message")
logger.info("User {name} logged in", name="Alice")
logger.error("Error: {error}", error="timeout")

# Add file output with rotation:
logger.add("app.log", rotation="10 MB", retention="7 days")

# Structured output:
logger.add("app.json", serialize=True)   # write JSON logs

# Context:
with logger.contextualize(request_id="req-123"):
    logger.info("Processing request")
    logger.info("Request complete")
'''


# ══════════════════════════════════════════════════════════════
# PART B — DEBUGGING
# ══════════════════════════════════════════════════════════════

# ── 1. breakpoint() — built-in Python debugger ───────────────
# Like debugger; in JavaScript
# When Python hits `breakpoint()`, execution pauses and pdb opens.

def buggy_function(data: list[int]) -> int:
    total = 0
    for item in data:
        # breakpoint()   ← uncomment to pause here and inspect
        total += item
    return total

# pdb commands:
#   n (next)       → execute next line
#   s (step)       → step INTO a function call
#   c (continue)   → run until next breakpoint
#   p expr         → print expression: p total, p item
#   pp expr        → pretty-print
#   l (list)       → show surrounding code
#   w (where)      → show call stack
#   q (quit)       → exit debugger
#   h (help)       → list all commands


# ── 2. VS Code Debugger (recommended for daily use) ──────────
# Create .vscode/launch.json:
VSCODE_LAUNCH_EXAMPLE = """
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: Current File",
      "type": "debugpy",
      "request": "launch",
      "program": "${file}",
      "console": "integratedTerminal",
      "justMyCode": true
    },
    {
      "name": "FastAPI",
      "type": "debugpy",
      "request": "launch",
      "module": "uvicorn",
      "args": ["myapp.main:app", "--reload"],
      "console": "integratedTerminal"
    },
    {
      "name": "pytest",
      "type": "debugpy",
      "request": "launch",
      "module": "pytest",
      "args": ["-v", "${file}"],
      "console": "integratedTerminal"
    }
  ]
}
"""
# In VS Code: set breakpoints by clicking the gutter (left of line numbers)
# Then press F5 to start debugging — same as Chrome DevTools


# ── 3. Useful debugging tricks ──────────────────────────────

# Print variable name and value simultaneously (Python 3.8+)
x = 42
name = "Alice"
items = [1, 2, 3]
print(f"{x=}")          # x=42
print(f"{name=}")       # name='Alice'
print(f"{items=}")      # items=[1, 2, 3]

# Inspect object attributes
class MyObj:
    def __init__(self):
        self.x = 1
        self.y = 2

obj = MyObj()
print(dir(obj))         # list all attributes and methods
print(vars(obj))        # {'x': 1, 'y': 2} — instance __dict__

import inspect
print(inspect.getsource(buggy_function))   # print source code of function!

# icecream — popular debugging library (install: uv add --dev icecream)
# from icecream import ic
# ic(x)        → prints: ic| x: 42
# ic(items)    → prints: ic| items: [1, 2, 3]
# ic()         → prints: ic| filename:line_number


# ── 4. Profiling — find slow code ───────────────────────────
import cProfile
import pstats

def slow():
    return sum(x**2 for x in range(100_000))

# Profile it:
with cProfile.Profile() as pr:
    slow()

stats = pstats.Stats(pr)
stats.sort_stats("cumulative")
# stats.print_stats(10)   # show top 10 slowest functions
