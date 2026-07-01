# ============================================================
# PHASE 4 — LESSON 2: Concurrency Patterns
# Real-world asyncio patterns you'll use constantly
# ============================================================
import asyncio
import time
import random


# ── 1. SEMAPHORE — RATE LIMITING ─────────────────────────────
# Limit the number of concurrent operations.
# JS: no built-in, you'd use a library like p-limit.
# Common use: cap concurrent HTTP requests to avoid overwhelming an API.

async def fetch(session_id: int, url: str, semaphore: asyncio.Semaphore) -> str:
    async with semaphore:   # blocks here if max concurrent reached
        print(f"  [{session_id}] fetching {url}")
        await asyncio.sleep(random.uniform(0.1, 0.4))   # simulate network
        return f"data from {url}"

async def rate_limited_fetches():
    semaphore = asyncio.Semaphore(3)   # max 3 concurrent at once

    urls = [f"https://api.example.com/item/{i}" for i in range(10)]

    start = time.perf_counter()
    results = await asyncio.gather(
        *[fetch(i, url, semaphore) for i, url in enumerate(urls)]
    )
    elapsed = time.perf_counter() - start

    print(f"Fetched {len(results)} items in {elapsed:.2f}s (max 3 concurrent)")

asyncio.run(rate_limited_fetches())


# ── 2. QUEUE — PRODUCER / CONSUMER ──────────────────────────
# Classic pattern for work distribution.
# JS: like EventEmitter + manual queue, but cleaner.

async def producer(queue: asyncio.Queue, n: int) -> None:
    """Puts n items onto the queue."""
    for i in range(n):
        await asyncio.sleep(0.05)   # simulate generating work
        item = f"task-{i}"
        await queue.put(item)
        print(f"  [producer] put {item} (queue size: {queue.qsize()})")
    # Signal consumers that work is done:
    await queue.put(None)   # sentinel value

async def consumer(queue: asyncio.Queue, worker_id: int) -> int:
    """Processes items from the queue until sentinel received."""
    processed = 0
    while True:
        item = await queue.get()
        if item is None:
            await queue.put(None)   # re-put sentinel for other consumers
            break
        await asyncio.sleep(0.1)   # simulate processing
        print(f"  [worker-{worker_id}] processed {item}")
        processed += 1
        queue.task_done()
    return processed

async def producer_consumer():
    queue: asyncio.Queue[str | None] = asyncio.Queue(maxsize=5)

    producer_task = asyncio.create_task(producer(queue, n=8))
    workers = [
        asyncio.create_task(consumer(queue, worker_id=i))
        for i in range(3)   # 3 concurrent consumers
    ]

    await producer_task
    counts = await asyncio.gather(*workers)
    print(f"Total processed: {sum(counts)}")

asyncio.run(producer_consumer())


# ── 3. ASYNCIO.WAIT — FINE-GRAINED CONTROL ──────────────────
# Unlike gather(), wait() lets you react to tasks as they complete.
# JS: like Promise.race() but for batches.

async def variable_task(n: int) -> str:
    delay = random.uniform(0.1, 0.5)
    await asyncio.sleep(delay)
    return f"task-{n} ({delay:.2f}s)"

async def process_as_completed():
    tasks = {asyncio.create_task(variable_task(i)) for i in range(5)}

    # RETURN_WHEN options:
    #   FIRST_COMPLETED  → return as soon as one task finishes
    #   FIRST_EXCEPTION  → return as soon as one task raises
    #   ALL_COMPLETED    → wait for all (same as gather but returns sets)

    print("Processing as tasks complete:")
    while tasks:
        done, tasks = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        for task in done:
            result = await task
            print(f"  Completed: {result}")

asyncio.run(process_as_completed())


# ── 4. ASYNCIO.GATHER WITH DYNAMIC TASKS ─────────────────────
# Common pattern: run gather over a list with a transformation

async def process_item(item: dict) -> dict:
    await asyncio.sleep(0.1)
    return {**item, "processed": True, "score": item["value"] * 2}

async def batch_process():
    items = [{"id": i, "value": i * 10} for i in range(8)]

    # Idiomatic way: unpack a list comprehension into gather
    results = await asyncio.gather(
        *[process_item(item) for item in items]
    )
    return results

results = asyncio.run(batch_process())
print(f"Processed {len(results)} items")
print(f"First: {results[0]}")


# ── 5. SHIELD — PROTECT FROM CANCELLATION ────────────────────
# If a task is cancelled (e.g., due to timeout), shielded
# inner tasks keep running.

async def important_cleanup() -> None:
    print("  Cleanup started — cannot be cancelled!")
    await asyncio.sleep(0.3)
    print("  Cleanup done.")

async def with_shield():
    try:
        await asyncio.wait_for(
            asyncio.shield(important_cleanup()),   # protect inner coro
            timeout=0.1   # outer timeout fires
        )
    except asyncio.TimeoutError:
        print("  Timed out, but cleanup continues in background...")
        await asyncio.sleep(0.4)   # let background cleanup finish

asyncio.run(with_shield())


# ── 6. RUN_IN_EXECUTOR — BRIDGE SYNC AND ASYNC ───────────────
# Run blocking (sync) code without blocking the event loop.
# JS equivalent: running a CPU-intensive task in a worker thread.

import concurrent.futures

def blocking_cpu_work(n: int) -> int:
    """Simulate CPU-bound work (e.g. image processing, encryption)."""
    return sum(i**2 for i in range(n))

def blocking_io_work(filename: str) -> str:
    """Simulate blocking I/O (legacy sync library, no async version)."""
    time.sleep(0.1)
    return f"content of {filename}"

async def mixed_async_sync():
    loop = asyncio.get_event_loop()

    # Run in thread pool (for blocking I/O — doesn't bypass GIL but frees event loop):
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        result = await loop.run_in_executor(
            executor,
            blocking_io_work,
            "large_file.txt"
        )
    print(f"I/O result: {result}")

    # Run in process pool (for CPU-bound — DOES bypass GIL):
    with concurrent.futures.ProcessPoolExecutor() as executor:
        result = await loop.run_in_executor(
            executor,
            blocking_cpu_work,
            1_000_000
        )
    print(f"CPU result: {result}")

    # asyncio.to_thread() — simpler API for thread pool (Python 3.9+):
    result = await asyncio.to_thread(blocking_io_work, "another_file.txt")
    print(f"to_thread result: {result}")

asyncio.run(mixed_async_sync())


# ── 7. ASYNCIO.EVENT — SIGNAL BETWEEN COROUTINES ─────────────
# Like a JS EventEmitter for signalling between coroutines.

async def waiter(event: asyncio.Event, name: str) -> None:
    print(f"  [{name}] waiting for signal...")
    await event.wait()   # blocks until event.set() is called
    print(f"  [{name}] signal received!")

async def signaller(event: asyncio.Event) -> None:
    await asyncio.sleep(0.2)
    print("  [signaller] setting event!")
    event.set()   # unblocks ALL waiting coroutines at once

async def event_example():
    event = asyncio.Event()
    await asyncio.gather(
        waiter(event, "A"),
        waiter(event, "B"),
        waiter(event, "C"),
        signaller(event),
    )

asyncio.run(event_example())


# ── 8. ASYNCIO PATTERNS CHEATSHEET ───────────────────────────
print("""
PATTERN                    | ASYNCIO                      | JS EQUIVALENT
──────────────────────────────────────────────────────────────────────
Run all, wait for all      | asyncio.gather(c1, c2, c3)  | Promise.all([p1,p2,p3])
Run all, get results early | asyncio.wait(FIRST_COMPLETED)| Promise.race() (sort of)
Run all, include errors    | gather(return_exceptions=True)| Promise.allSettled()
Timeout on one             | asyncio.wait_for(c, 5.0)    | Promise.race([p, timeout])
Fire and forget            | asyncio.create_task(c)      | p (unawaited Promise)
Rate limit                 | asyncio.Semaphore(n)        | p-limit(n)
Background work queue      | asyncio.Queue()             | custom queue + EventEmitter
Run blocking code          | asyncio.to_thread(fn)       | new Worker() / setTimeout
Signal between tasks       | asyncio.Event()             | EventEmitter
""")
