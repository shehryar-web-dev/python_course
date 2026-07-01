# ============================================================
# PHASE 4 — Interview Questions & Answers
# ============================================================
import asyncio
import threading
import time


# ── Q1: What is the GIL and how does it affect concurrency? ──

# ANSWER:
# GIL = Global Interpreter Lock — a mutex in CPython that allows only
# ONE thread to execute Python bytecode at a time, even on multi-core CPUs.
#
# Effects:
# - threading for CPU-bound work gives NO speedup (threads fight over GIL)
# - threading for I/O-bound work DOES help (GIL releases during I/O waits)
# - asyncio is unaffected (single-threaded by design)
# - multiprocessing bypasses GIL completely (separate processes)
#
# JS has NO equivalent — Node.js is single-threaded (no GIL needed),
# but Worker Threads do run in parallel without a lock.

def cpu_work(n):
    return sum(i**2 for i in range(n))

# Threading adds OVERHEAD but no parallelism for CPU:
start = time.perf_counter()
threads = [threading.Thread(target=cpu_work, args=(100_000,)) for _ in range(3)]
for t in threads: t.start()
for t in threads: t.join()
print(f"3 threads, CPU-bound: {time.perf_counter() - start:.3f}s  ← same or SLOWER than serial")

# asyncio is fine for I/O — single thread, cooperative:
async def show_concurrent_io():
    await asyncio.gather(
        asyncio.sleep(0.2),
        asyncio.sleep(0.2),
        asyncio.sleep(0.2),
    )  # ~0.2s total, not 0.6s — concurrent I/O

asyncio.run(show_concurrent_io())


# ── Q2: asyncio vs threading vs multiprocessing — when each? ──

# ANSWER:
# asyncio      → I/O-bound + async/await available (HTTP, DB, files)
#                Single thread, cooperative multitasking. Most efficient for I/O.
# threading    → I/O-bound + using sync-only library (requests, old drivers)
#                Multiple threads; GIL releases during I/O so it works.
# multiprocessing → CPU-bound (ML training, image processing, data crunching)
#                Each process has its own GIL. True parallelism on multi-core.
#
# Rule of thumb:
#   async I/O → asyncio
#   sync I/O  → ThreadPoolExecutor
#   CPU work  → ProcessPoolExecutor


# ── Q3: What does await ACTUALLY do? ─────────────────────────

# ANSWER:
# `await expr` does three things:
# 1. Evaluates `expr` to get an awaitable (coroutine, Task, or Future)
# 2. SUSPENDS the current coroutine — gives control back to the event loop
# 3. The event loop checks what else is ready and runs it
# 4. When the awaitable completes, the event loop RESUMES this coroutine
#    with the result
#
# Crucially: await only works inside `async def` functions.
# You can only await things that are "awaitable": coroutines, Tasks, Futures.
# time.sleep() is NOT awaitable — use asyncio.sleep() instead.

async def explain_await():
    print("A: before await")
    result = await asyncio.sleep(0)  # yield control (even with delay=0)
    print("A: after await — control was yielded and returned")
    return result

async def other_task():
    print("B: ran while A was awaiting")

async def demo():
    task_b = asyncio.create_task(other_task())
    await explain_await()
    await task_b

asyncio.run(demo())
# Output: A: before await → B: ran while A was awaiting → A: after await


# ── Q4: asyncio.gather() vs asyncio.create_task() ────────────

# ANSWER:
# create_task(coro):
#   - Schedules the coroutine to run NOW (immediately in background)
#   - Returns a Task object — you can await it later
#   - Fire-and-forget: task runs even if you never await the Task
#   - Like spawning a background job

# gather(*coros):
#   - Takes coroutines (or tasks) and runs them ALL concurrently
#   - Waits for ALL to complete and returns their results in order
#   - If one raises, gather raises (unless return_exceptions=True)
#   - Like Promise.all()

async def difference():
    # create_task: task starts running immediately, you get a handle
    task = asyncio.create_task(asyncio.sleep(0.1))
    # ... do other things ...
    result = await task  # wait when you need the result

    # gather: cleaner when you want results from multiple coros
    r1, r2 = await asyncio.gather(asyncio.sleep(0.1), asyncio.sleep(0.2))

    # gather internally creates tasks — these are equivalent:
    t1 = asyncio.create_task(asyncio.sleep(0.1))
    t2 = asyncio.create_task(asyncio.sleep(0.2))
    r1, r2 = await asyncio.gather(t1, t2)

asyncio.run(difference())


# ── Q5: How do you run blocking sync code inside async code? ──

# ANSWER:
# Option 1: asyncio.to_thread() — simplest (Python 3.9+)
#   Runs sync function in a thread pool. Frees the event loop.
#   GIL still applies, so no CPU parallelism.

import time as _time

def blocking_sync():
    _time.sleep(0.1)
    return "done"

async def use_to_thread():
    result = await asyncio.to_thread(blocking_sync)
    print(f"to_thread result: {result}")

asyncio.run(use_to_thread())

# Option 2: loop.run_in_executor() — more control
import concurrent.futures

async def use_executor():
    loop = asyncio.get_event_loop()

    # Thread pool (I/O):
    with concurrent.futures.ThreadPoolExecutor() as tp:
        result = await loop.run_in_executor(tp, blocking_sync)

    # Process pool (CPU — bypasses GIL):
    def cpu_fn():
        return sum(range(1_000_000))

    # Uncomment to test (requires __main__ on Windows):
    # with concurrent.futures.ProcessPoolExecutor() as pp:
    #     result = await loop.run_in_executor(pp, cpu_fn)

asyncio.run(use_executor())


# ── Q6: What happens when time.sleep() is called in async code? ──

# ANSWER:
# time.sleep() is a BLOCKING call. When it runs inside a coroutine,
# it blocks the ENTIRE event loop. No other coroutine can run.
# It's the #1 async gotcha in Python.

async def bad():
    print("bad: sleeping (blocks event loop)...")
    _time.sleep(0.2)           # BLOCKS — nothing else runs
    print("bad: done")

async def good():
    print("good: sleeping (yields control)...")
    await asyncio.sleep(0.2)   # yields — other coroutines run
    print("good: done")

# Demonstrate the blocking effect:
async def demo_blocking():
    start = _time.perf_counter()
    await asyncio.gather(bad(), asyncio.sleep(0.05))
    print(f"bad+task: {_time.perf_counter()-start:.2f}s  ← ~0.2s, not 0.05s")

    start = _time.perf_counter()
    await asyncio.gather(good(), asyncio.sleep(0.05))
    print(f"good+task: {_time.perf_counter()-start:.2f}s  ← ~0.2s concurrent")

asyncio.run(demo_blocking())

# Rule: in async code, NEVER use: time.sleep(), requests.get(),
# open() for large files, or any CPU-intensive loop.
# Replace with: asyncio.sleep(), httpx, aiofiles, asyncio.to_thread()


# ── Q7: What is asyncio.Semaphore and when do you use it? ────

# ANSWER:
# asyncio.Semaphore(n) — allows at most n coroutines to be in a
# critical section simultaneously. Like a permit system.
#
# Use when:
# - Rate limiting API calls (max 10 concurrent requests to GitHub API)
# - Limiting DB connections (don't open 1000 connections at once)
# - Throttling resource-intensive operations

async def demo_semaphore():
    sem = asyncio.Semaphore(2)   # max 2 concurrent

    async def worker(i):
        async with sem:           # blocks if 2 already inside
            print(f"  Worker {i} started")
            await asyncio.sleep(0.2)
            print(f"  Worker {i} done")

    await asyncio.gather(*[worker(i) for i in range(5)])
    # Workers run in pairs: (0,1), (2,3), (4)

asyncio.run(demo_semaphore())


# ── Q8: How do you cancel an async task? ─────────────────────

# ANSWER:
# task.cancel() sends a CancelledError to the task at its next await.
# The task can catch it and clean up, or let it propagate.

async def cancellable_task():
    try:
        print("  Task: starting long operation...")
        await asyncio.sleep(10)   # will be cancelled
        print("  Task: done (never reached)")
    except asyncio.CancelledError:
        print("  Task: cancelled! cleaning up...")
        # do cleanup here
        raise   # ALWAYS re-raise CancelledError

async def demo_cancel():
    task = asyncio.create_task(cancellable_task())
    await asyncio.sleep(0.1)   # let task start
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        print("  Main: task was cancelled successfully")

asyncio.run(demo_cancel())
