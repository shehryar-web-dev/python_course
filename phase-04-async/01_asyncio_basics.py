# ============================================================
# PHASE 4 — LESSON 1: asyncio Basics
# ============================================================
# You already know async/await from Node.js — the SYNTAX is
# almost identical. The MENTAL MODEL has 3 key differences.
#
# DIFFERENCE 1: Python is synchronous by default.
#   Node.js: the event loop is ALWAYS running. Any file is async.
#   Python:  the event loop must be STARTED explicitly with asyncio.run().
#
# DIFFERENCE 2: async functions don't run until awaited.
#   Node.js: an async function can be "fire and forget" implicitly.
#   Python:  calling an async function returns a coroutine object — nothing runs.
#            You MUST await it or schedule it explicitly.
#
# DIFFERENCE 3: sync code BLOCKS the event loop.
#   Node.js: JS is non-blocking by nature (no GIL, no blocking stdlib).
#   Python:  time.sleep(), file I/O, CPU work all BLOCK asyncio.
#            Use asyncio.sleep(), aiofiles, or run_in_executor() instead.
# ============================================================
import asyncio
import time


# ── 1. THE COROUTINE ─────────────────────────────────────────
# `async def` creates a coroutine function.
# Calling it does NOT run it — it returns a coroutine object.

async def greet(name: str) -> str:
    return f"Hello, {name}!"

# This is a coroutine object — NOT the result yet:
coro = greet("Alice")
print(type(coro))   # <class 'coroutine'>
coro.close()        # must close unused coroutines to avoid warnings

# To actually RUN it:
result = asyncio.run(greet("Alice"))   # starts event loop, runs coroutine, returns result
print(result)   # Hello, Alice!

# JS comparison:
# async function greet(name) { return `Hello, ${name}!`; }
# greet("Alice")           → returns a Promise (like Python's coroutine)
# await greet("Alice")     → same in both languages
# asyncio.run(greet(...))  → like: (async () => { await greet(...) })()


# ── 2. AWAIT — PAUSE AND YIELD ───────────────────────────────
# `await` suspends the current coroutine and gives control back
# to the event loop, which can run other coroutines in the meantime.
# It resumes when the awaited operation is ready.

async def slow_operation(name: str, seconds: float) -> str:
    print(f"  [{name}] starting...")
    await asyncio.sleep(seconds)   # NON-BLOCKING pause (like setTimeout but awaitable)
    print(f"  [{name}] done after {seconds}s")
    return f"{name} completed"

# Sequential — same as JavaScript sequential awaits
async def sequential():
    start = time.perf_counter()

    result1 = await slow_operation("Task A", 1.0)
    result2 = await slow_operation("Task B", 1.0)

    elapsed = time.perf_counter() - start
    print(f"Sequential total: {elapsed:.2f}s")   # ~2.0s — one after the other
    return [result1, result2]

asyncio.run(sequential())


# ── 3. ASYNCIO.GATHER — RUN CONCURRENTLY ─────────────────────
# JS:  Promise.all([p1, p2, p3])
# PY:  asyncio.gather(coro1, coro2, coro3)
#
# gather() runs all coroutines CONCURRENTLY — they overlap in time.
# Total time = longest task, not sum of all tasks.

async def concurrent():
    start = time.perf_counter()

    # All three start immediately and run concurrently:
    results = await asyncio.gather(
        slow_operation("Task A", 1.0),
        slow_operation("Task B", 0.5),
        slow_operation("Task C", 0.8),
    )

    elapsed = time.perf_counter() - start
    print(f"Concurrent total: {elapsed:.2f}s")   # ~1.0s — limited by slowest
    print(f"Results: {results}")

asyncio.run(concurrent())


# ── 4. ASYNCIO.CREATE_TASK — FIRE AND FORGET ─────────────────
# Like gather() but you can start the task and do other work
# before waiting for it. Like Promise without await.

async def with_tasks():
    start = time.perf_counter()

    # Schedule tasks to run — they start immediately in background:
    task_a = asyncio.create_task(slow_operation("A", 1.0), name="task-a")
    task_b = asyncio.create_task(slow_operation("B", 0.5), name="task-b")

    print("Tasks scheduled. Doing other work...")
    await asyncio.sleep(0.1)   # can do something else while tasks run
    print("Other work done. Waiting for tasks...")

    result_a = await task_a   # wait for task_a
    result_b = await task_b   # already done (0.5s < 1.0s), returns immediately

    elapsed = time.perf_counter() - start
    print(f"Total: {elapsed:.2f}s")   # ~1.0s

asyncio.run(with_tasks())


# ── 5. ASYNCIO.WAIT_FOR — TIMEOUT ────────────────────────────
# JS:  Promise.race([fetch(url), new Promise((_, r) => setTimeout(r, 5000))])
# PY:  asyncio.wait_for(coro, timeout=5.0)

async def with_timeout():
    try:
        result = await asyncio.wait_for(
            slow_operation("Slow", 2.0),
            timeout=1.0   # give it max 1 second
        )
        print(result)
    except asyncio.TimeoutError:
        print("Operation timed out!")

asyncio.run(with_timeout())


# ── 6. ERROR HANDLING ────────────────────────────────────────
# Same as JS — exceptions propagate through await

async def might_fail(should_fail: bool) -> str:
    await asyncio.sleep(0.1)
    if should_fail:
        raise ValueError("Something went wrong!")
    return "success"

async def handle_errors():
    # Single error:
    try:
        result = await might_fail(True)
    except ValueError as e:
        print(f"Caught: {e}")

    # In gather() — by default, first exception cancels the rest:
    try:
        results = await asyncio.gather(
            might_fail(False),
            might_fail(True),   # this raises
            might_fail(False),
        )
    except ValueError as e:
        print(f"gather raised: {e}")

    # With return_exceptions=True — like Promise.allSettled()
    # exceptions are RETURNED as values instead of raising:
    results = await asyncio.gather(
        might_fail(False),
        might_fail(True),
        might_fail(False),
        return_exceptions=True   # JS: Promise.allSettled()
    )
    for r in results:
        if isinstance(r, Exception):
            print(f"  Error: {r}")
        else:
            print(f"  OK: {r}")

asyncio.run(handle_errors())


# ── 7. ASYNC CONTEXT MANAGERS ────────────────────────────────
# `async with` — for resources that need async setup/teardown
# Most common: HTTP sessions, DB connections

from contextlib import asynccontextmanager

@asynccontextmanager
async def managed_connection(host: str):
    print(f"  Connecting to {host}...")
    await asyncio.sleep(0.05)   # simulate connection time
    try:
        yield {"host": host, "connected": True}
    finally:
        print(f"  Disconnecting from {host}...")
        await asyncio.sleep(0.01)   # simulate cleanup

async def use_connection():
    async with managed_connection("localhost") as conn:
        print(f"  Using connection: {conn}")
        await asyncio.sleep(0.1)
    print("  Connection closed automatically")

asyncio.run(use_connection())


# ── 8. ASYNC GENERATORS ──────────────────────────────────────
# `async for` — iterate over async sources (streams, DB cursors, queues)

async def async_range(start: int, stop: int, delay: float = 0.1):
    """Async generator — yields numbers with a delay between each."""
    for i in range(start, stop):
        await asyncio.sleep(delay)   # simulate async data source
        yield i

async def consume_stream():
    async for number in async_range(1, 6, delay=0.05):
        print(f"  Received: {number}")

asyncio.run(consume_stream())


# ── 9. THE EVENT LOOP — MENTAL MODEL ────────────────────────
# The event loop is a scheduler. It:
# 1. Runs coroutines until they hit an `await`
# 2. Suspends them and checks what's ready (I/O events, timers)
# 3. Resumes coroutines whose awaited operation is done
# 4. Repeats forever (until asyncio.run() finishes)
#
# KEY: Only ONE coroutine runs at a time (single-threaded).
# Concurrency comes from SWITCHING between coroutines at await points.
# This is identical to Node.js's event loop model.
#
# BLOCKING THE LOOP: if you call time.sleep(1) in a coroutine,
# NO other coroutine can run for that entire second.
# Always use asyncio.sleep() instead of time.sleep() in async code.

async def blocking_bad():
    print("Starting blocking operation (BAD)")
    time.sleep(1)           # blocks the ENTIRE event loop for 1s
    print("Done — but nothing else could run during that 1s")

async def non_blocking_good():
    print("Starting non-blocking operation (GOOD)")
    await asyncio.sleep(1)  # yields control — other coroutines can run
    print("Done — other coroutines ran while we waited")
