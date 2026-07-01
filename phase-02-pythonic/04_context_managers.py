# ============================================================
# PHASE 2 — LESSON 4: Context Managers
# The `with` statement — guaranteed setup and cleanup
# ============================================================
# JS has no direct equivalent, but think of it as a try/finally
# with automatic resource management — like Node.js streams
# with `.on('close')` but guaranteed to run even on exception.
import time
import contextlib


# ── 1. WHY CONTEXT MANAGERS EXIST ───────────────────────────
# Without context manager — manual, error-prone:
f = open("test.txt", "w")
try:
    f.write("data")
finally:
    f.close()    # must close even if write throws

# With context manager — clean, guaranteed:
with open("test.txt", "w") as f:
    f.write("data")
# f.close() is called automatically here, even if exception occurs
# This is the "context manager protocol"


# ── 2. HOW IT WORKS: __enter__ and __exit__ ──────────────────
# Any class with __enter__ and __exit__ can be used with `with`

class ManagedResource:
    def __enter__(self):
        print("  [enter] Resource acquired")
        return self         # this is assigned to `as` variable

    def __exit__(self, exc_type, exc_val, exc_tb):
        print(f"  [exit]  Resource released (exception: {exc_type})")
        return False        # False = don't suppress exceptions

with ManagedResource() as resource:
    print(f"  [body]  Using {resource}")

print("After with block — resource is cleaned up")

# Exception handling in __exit__:
class SuppressErrors:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is ValueError:
            print(f"Suppressing ValueError: {exc_val}")
            return True    # True = suppress the exception
        return False       # re-raise any other exception

with SuppressErrors():
    raise ValueError("This is suppressed!")

print("Execution continues — ValueError was swallowed")


# ── 3. contextlib.contextmanager — THE EASY WAY ──────────────
# Use a generator with @contextmanager instead of a class.
# Everything BEFORE yield = __enter__
# The yield value = what `as` receives
# Everything AFTER yield = __exit__

@contextlib.contextmanager
def timer_ctx(label=""):
    start = time.perf_counter()
    try:
        yield        # body of the `with` block runs here
    finally:
        elapsed = time.perf_counter() - start
        print(f"{label}: {elapsed:.4f}s")

with timer_ctx("Computing sum"):
    total = sum(range(1_000_000))

print(f"Result: {total}")


# Another example — temporarily change a dict/config and restore it
@contextlib.contextmanager
def temporary_config(config, **overrides):
    """Temporarily override config keys, restore on exit."""
    original = {k: config.get(k) for k in overrides}
    config.update(overrides)
    try:
        yield config
    finally:
        config.update(original)  # always restore

app_config = {"debug": False, "log_level": "INFO"}

with temporary_config(app_config, debug=True, log_level="DEBUG") as cfg:
    print(cfg)   # {'debug': True, 'log_level': 'DEBUG'}

print(app_config)   # {'debug': False, 'log_level': 'INFO'} — restored


# ── 4. MULTIPLE CONTEXT MANAGERS ─────────────────────────────
# Python 3.10+: nest them in one with statement

# Old style (nested):
# with open("a.txt") as a:
#     with open("b.txt") as b:
#         ...

# Modern (parenthesized):
with (
    open("test.txt", "r") as src,
    open("test_copy.txt", "w") as dst,
):
    dst.write(src.read())

import os
os.remove("test.txt")
os.remove("test_copy.txt")


# ── 5. CONTEXTLIB UTILITIES ──────────────────────────────────

# suppress — ignore specific exceptions (cleaner than try/except/pass)
with contextlib.suppress(FileNotFoundError):
    os.remove("nonexistent_file.txt")   # silently ignored
# equivalent to:
# try:
#     os.remove("nonexistent_file.txt")
# except FileNotFoundError:
#     pass

# nullcontext — a no-op context manager (useful for optional contexts)
def process(data, debug=False):
    ctx = timer_ctx("process") if debug else contextlib.nullcontext()
    with ctx:
        return [x * 2 for x in data]

process([1, 2, 3], debug=True)
process([1, 2, 3], debug=False)   # no timer overhead


# ── 6. ASYNC CONTEXT MANAGERS ────────────────────────────────
# Used with database connections, HTTP sessions in async code
# (Preview — covered fully in Phase 4)

@contextlib.asynccontextmanager
async def database_session():
    print("  Connecting to DB...")
    try:
        yield {"connected": True}    # your session object
    finally:
        print("  Closing DB connection...")

# Usage:
# async with database_session() as db:
#     await db.execute("SELECT ...")


# ── 7. REAL PATTERNS YOU'LL USE ──────────────────────────────

# DB transaction — commit on success, rollback on exception
@contextlib.contextmanager
def db_transaction(connection):
    try:
        yield connection
        connection.commit()           # success path
    except Exception:
        connection.rollback()         # failure path
        raise

# Temporary directory — create, use, auto-delete
import tempfile
with tempfile.TemporaryDirectory() as tmp_dir:
    print(f"Working in {tmp_dir}")
    tmp_path = os.path.join(tmp_dir, "work.txt")
    with open(tmp_path, "w") as f:
        f.write("temporary data")
# tmp_dir and all its contents are deleted here

# Redirect stdout (useful in testing)
import io
with contextlib.redirect_stdout(io.StringIO()) as captured:
    print("This is captured, not printed to console")
output = captured.getvalue()
print(f"Captured: {output!r}")
