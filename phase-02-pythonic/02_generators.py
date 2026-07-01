# ============================================================
# PHASE 2 — LESSON 2: Generators & Iterators
# Lazy evaluation — produce values on demand, one at a time
# ============================================================
# JS comparison: generators exist in JS too (function*) but are
# rarely used. In Python, they're idiomatic and appear constantly
# in production code, especially in data/AI pipelines.


# ── 1. THE ITERATION PROTOCOL ────────────────────────────────
# Understanding HOW Python's for loop works under the hood

# When you write:
#   for item in some_object:
#
# Python actually calls:
#   iterator = iter(some_object)     # calls some_object.__iter__()
#   while True:
#       try:
#           item = next(iterator)    # calls iterator.__next__()
#       except StopIteration:
#           break

my_list = [10, 20, 30]
iterator = iter(my_list)     # get iterator from list

print(next(iterator))   # 10
print(next(iterator))   # 20
print(next(iterator))   # 30
# print(next(iterator)) # StopIteration — iterator exhausted


# ── 2. GENERATOR FUNCTIONS (yield) ───────────────────────────
# A function with `yield` is a generator function.
# Calling it returns a generator object — it does NOT run yet.
# Each call to next() runs until the next `yield`, then pauses.

def count_up(start, end):
    """Yields numbers from start to end — like range() but custom."""
    n = start
    while n <= end:
        print(f"  [generator] yielding {n}")
        yield n       # pause here, return n to caller
        n += 1        # resume here on next next() call
    # function ends → StopIteration raised automatically

print("Creating generator...")
gen = count_up(1, 3)          # NOT running yet — just creates the object
print(f"Generator object: {gen}")

print("\nIterating:")
for num in gen:               # each iteration calls next(gen)
    print(f"  [caller] received {num}")

# Output shows interleaved: generator yields, caller receives, repeat

# ── KEY INSIGHT ──────────────────────────────────────────────
# A list loads ALL values into memory immediately.
# A generator produces ONE value at a time, on demand.
# This is the difference between eager and lazy evaluation.

def squares_list(n):
    return [x**2 for x in range(n)]     # all n values in memory at once

def squares_gen(n):
    for x in range(n):
        yield x**2                       # one value at a time

# Both are iterable — but generator uses O(1) memory vs O(n)
for s in squares_gen(5):
    print(s, end=" ")
print()


# ── 3. GENERATOR WITH SEND AND RETURN ────────────────────────
# Generators are bidirectional — you can send values into them.
# This is how coroutines work (used internally by asyncio).

def accumulator():
    total = 0
    while True:
        value = yield total    # yield current total, receive new value
        if value is None:
            break
        total += value

acc = accumulator()
next(acc)                 # advance to first yield (priming)
print(acc.send(10))       # 10
print(acc.send(20))       # 30
print(acc.send(5))        # 35


# ── 4. YIELD FROM ────────────────────────────────────────────
# Delegate to another iterable — chains generators cleanly

def flatten(nested):
    for item in nested:
        if isinstance(item, list):
            yield from flatten(item)   # recurse into nested lists
        else:
            yield item

data = [1, [2, 3, [4, 5]], 6, [7, [8, 9]]]
print(list(flatten(data)))   # [1, 2, 3, 4, 5, 6, 7, 8, 9]

# yield from also works with any iterable
def chain(*iterables):
    for it in iterables:
        yield from it

print(list(chain([1, 2], [3, 4], [5])))   # [1, 2, 3, 4, 5]


# ── 5. REAL-WORLD PATTERNS ───────────────────────────────────

# Pattern 1: Read a large file line by line (never load all into memory)
def read_large_file(path):
    with open(path, "r") as f:
        for line in f:
            yield line.strip()

# Pattern 2: Paginate API responses
def paginate(fetch_fn, page_size=100):
    """Fetch pages from an API until empty."""
    page = 1
    while True:
        results = fetch_fn(page=page, size=page_size)
        if not results:
            break
        yield from results    # yield each item from this page
        page += 1

# Pattern 3: Infinite sequences
def fibonacci():
    """Yields Fibonacci numbers forever."""
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b

# Take first 10 Fibonacci numbers
fib = fibonacci()
first_10 = [next(fib) for _ in range(10)]
print(first_10)   # [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]

# Pattern 4: Data pipeline — chain generators like Unix pipes
# This is the pattern used in ML data loading pipelines

def read_data():
    raw = [" Alice,30 ", " BOB,25 ", " charlie,35 "]
    for row in raw:
        yield row

def clean(rows):
    for row in rows:
        yield row.strip()

def parse(rows):
    for row in rows:
        name, age = row.split(",")
        yield {"name": name.strip().title(), "age": int(age.strip())}

def filter_adults(records):
    for r in records:
        if r["age"] >= 18:
            yield r

# Chain the pipeline — each stage is lazy
pipeline = filter_adults(parse(clean(read_data())))

for person in pipeline:
    print(person)
# Nothing runs until we iterate — each record flows through all stages


# ── 6. ITERTOOLS — STANDARD LIBRARY FOR ITERATORS ────────────
import itertools

# chain — concatenate iterables (like yield from but built-in)
combined = list(itertools.chain([1, 2], [3, 4], [5]))
print(combined)   # [1, 2, 3, 4, 5]

# islice — take N items from any iterable (like JS .slice but lazy)
fib = fibonacci()
print(list(itertools.islice(fib, 10)))   # first 10 Fibonacci

# takewhile / dropwhile — conditional slicing
nums = [2, 4, 6, 7, 8, 10]
print(list(itertools.takewhile(lambda x: x % 2 == 0, nums)))  # [2, 4, 6]
print(list(itertools.dropwhile(lambda x: x % 2 == 0, nums)))  # [7, 8, 10]

# groupby — group consecutive equal elements
data = [1, 1, 2, 2, 2, 3, 1, 1]
for key, group in itertools.groupby(data):
    print(key, list(group))
# 1 [1, 1] / 2 [2, 2, 2] / 3 [3] / 1 [1, 1]

# combinations / permutations — combinatorics
items = ["A", "B", "C"]
print(list(itertools.combinations(items, 2)))    # [('A','B'), ('A','C'), ('B','C')]
print(list(itertools.permutations(items, 2)))    # all orderings

# product — Cartesian product (nested for loops)
sizes   = ["S", "M", "L"]
colors  = ["red", "blue"]
variants = list(itertools.product(sizes, colors))
print(variants)   # [('S','red'), ('S','blue'), ('M','red'), ...]
