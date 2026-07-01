# ============================================================
# PHASE 4 — LESSON 3: The GIL — Python's Biggest Gotcha
# ============================================================
# The GIL (Global Interpreter Lock) is the most important
# Python concept that has NO equivalent in Node.js.
# Understanding it determines which concurrency tool you reach for.
# ============================================================
import asyncio
import time
import threading
import multiprocessing
import concurrent.futures


# ── WHAT IS THE GIL? ─────────────────────────────────────────
# The GIL is a mutex (lock) in CPython (the standard Python interpreter)
# that allows only ONE thread to execute Python bytecode at a time.
#
# Even if you create 8 threads on an 8-core machine,
# only 1 thread executes Python code at any given moment.
#
# WHY DOES IT EXIST?
# CPython's memory management (reference counting) is not thread-safe.
# The GIL was a pragmatic solution that made CPython simpler to build
# and faster for single-threaded code.
#
# Python 3.13+ has a "free-threaded" mode (GIL optional) — but it's
# experimental. The GIL remains the default and will for years.


# ── THE THREE CONCURRENCY MODELS ─────────────────────────────
print("=" * 60)
print("DEMONSTRATING THE THREE CONCURRENCY MODELS")
print("=" * 60)

def cpu_task(n: int) -> int:
    """Pure CPU work — no I/O."""
    return sum(i * i for i in range(n))

def io_task(seconds: float) -> str:
    """Simulates blocking I/O (file read, network)."""
    time.sleep(seconds)
    return f"done after {seconds}s"


# ── MODEL 1: asyncio (single-threaded, cooperative) ──────────
# Best for: I/O-bound work (HTTP calls, DB queries, file reads)
# NOT for: CPU-bound work
#
# How: One thread, event loop switches between coroutines at await points.
# GIL impact: IRRELEVANT — asyncio is single-threaded anyway.

async def asyncio_model():
    start = time.perf_counter()
    results = await asyncio.gather(
        asyncio.to_thread(io_task, 0.3),
        asyncio.to_thread(io_task, 0.3),
        asyncio.to_thread(io_task, 0.3),
    )
    elapsed = time.perf_counter() - start
    print(f"\nasyncio (I/O x3): {elapsed:.2f}s — ~0.3s (concurrent)")

asyncio.run(asyncio_model())


# ── MODEL 2: threading (multiple threads, GIL applies) ────────
# Best for: I/O-bound work when you CAN'T use asyncio
#           (e.g., using a legacy sync library like requests)
# NOT for: CPU-bound work (GIL prevents true parallelism)
#
# GIL releases during I/O — so threads DO help for I/O.
# GIL does NOT release during CPU computation — threads hurt for CPU.

def threading_io():
    start = time.perf_counter()
    threads = [threading.Thread(target=io_task, args=(0.3,)) for _ in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.perf_counter() - start
    print(f"threading (I/O x3): {elapsed:.2f}s — ~0.3s (concurrent, GIL released during I/O)")

def threading_cpu():
    start = time.perf_counter()
    n = 500_000
    threads = [threading.Thread(target=cpu_task, args=(n,)) for _ in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.perf_counter() - start
    print(f"threading (CPU x3): {elapsed:.2f}s — GIL causes threads to FIGHT, no speedup")

threading_io()
threading_cpu()


# ── MODEL 3: multiprocessing (separate processes, no GIL) ────
# Best for: CPU-bound work (ML training, image processing, crypto)
# NOT for: I/O-bound work (process creation overhead isn't worth it)
#
# Each process has its OWN Python interpreter and GIL.
# True parallelism — runs on multiple CPU cores simultaneously.
# Downside: process creation is slow (~100ms), inter-process communication
# requires serialization (pickle), no shared memory.

def multiprocessing_cpu():
    start = time.perf_counter()
    n = 500_000
    with multiprocessing.Pool(processes=3) as pool:
        results = pool.map(cpu_task, [n, n, n])
    elapsed = time.perf_counter() - start
    print(f"multiprocessing (CPU x3): {elapsed:.2f}s — true parallelism!")

# Note: on Windows, multiprocessing requires __main__ guard:
if __name__ == "__main__":
    multiprocessing_cpu()


# ── MODEL 4: concurrent.futures — HIGH-LEVEL API ─────────────
# Wraps both threads and processes with a clean, unified API.
# JS equivalent: Worker Threads with a Promise-based wrapper.

def use_concurrent_futures():
    n = 500_000

    # ThreadPoolExecutor — for I/O bound
    print("\nThreadPoolExecutor (I/O):")
    start = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(io_task, 0.3) for _ in range(3)]
        results = [f.result() for f in concurrent.futures.as_completed(futures)]
    print(f"  Done: {time.perf_counter() - start:.2f}s")

    # ProcessPoolExecutor — for CPU bound
    print("ProcessPoolExecutor (CPU):")
    start = time.perf_counter()
    with concurrent.futures.ProcessPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(cpu_task, n) for _ in range(3)]
        results = [f.result() for f in concurrent.futures.as_completed(futures)]
    print(f"  Done: {time.perf_counter() - start:.2f}s — faster than single-threaded")

if __name__ == "__main__":
    use_concurrent_futures()


# ── DECISION GUIDE ───────────────────────────────────────────
print("""
CONCURRENCY DECISION GUIDE
══════════════════════════
Is your bottleneck I/O? (network, disk, DB, API calls)
  → asyncio (best option — most efficient)
  → threading with ThreadPoolExecutor (if using sync-only library)

Is your bottleneck CPU? (ML, image processing, data crunching)
  → multiprocessing / ProcessPoolExecutor
  → asyncio.to_thread() + ProcessPoolExecutor for mixed workloads

Quick rule:
  I/O-bound   → asyncio or threads   (GIL released during I/O)
  CPU-bound   → multiprocessing       (bypasses GIL entirely)
  Mixed work  → asyncio + asyncio.to_thread() / run_in_executor()
""")


# ── COMMON MISTAKE: USING time.sleep IN ASYNC CODE ───────────
async def bad_example():
    """This BLOCKS the event loop — no other coroutine can run."""
    time.sleep(1)           # sync sleep BLOCKS everything

async def good_example():
    """This yields control — other coroutines run concurrently."""
    await asyncio.sleep(1)  # async sleep — cooperative

# Similarly for CPU work in async code:
async def async_with_cpu_work():
    # BAD: blocks event loop during heavy computation
    result = cpu_task(10_000_000)

    # GOOD: run in thread pool (frees event loop, but GIL still limits parallelism)
    result = await asyncio.to_thread(cpu_task, 10_000_000)

    # BEST for true CPU parallelism: use ProcessPoolExecutor
    loop = asyncio.get_event_loop()
    with concurrent.futures.ProcessPoolExecutor() as pool:
        result = await loop.run_in_executor(pool, cpu_task, 10_000_000)
