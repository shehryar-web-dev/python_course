# ============================================================
# PHASE 2 — Interview Questions & Answers
# ============================================================


# ── Q1: __str__ vs __repr__ — what's the difference? ─────────

# ANSWER:
# __repr__: Unambiguous, developer-facing. Goal: ideally valid Python
#           to recreate the object. Called in REPL, logging, repr().
# __str__:  Human-readable, user-facing. Called by print() and str().
# If only __repr__ is defined, Python uses it for both.
# If only __str__ is defined, __repr__ falls back to the default <ClassName object at 0x...>

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Point({self.x!r}, {self.y!r})"   # ideally: eval(repr(p)) == p

    def __str__(self):
        return f"({self.x}, {self.y})"

p = Point(1, 2)
print(repr(p))   # Point(1, 2)    ← for developers, REPL
print(str(p))    # (1, 2)         ← for users, print()
print(p)         # (1, 2)         ← print() calls __str__

# In a container, Python calls __repr__ on items:
print([p, Point(3, 4)])   # [Point(1, 2), Point(3, 4)]


# ── Q2: Generator vs list — when to use each? ────────────────

# ANSWER:
# List: eager — computes and stores ALL values in memory immediately.
# Generator: lazy — computes ONE value at a time, on demand. O(1) memory.

# Use a GENERATOR when:
# 1. The dataset is too large to fit in memory (log files, DB rows, ML data)
# 2. You only need to iterate ONCE (no re-use)
# 3. You might stop early (no wasted computation)
# 4. Piping data through stages (Unix-pipe pattern)

# Real AI/data example:
def load_training_data(filepath):
    """Read a large CSV line by line — never loads the whole file."""
    with open(filepath) as f:
        header = next(f).strip().split(",")
        for line in f:
            values = line.strip().split(",")
            yield dict(zip(header, values))
# This can process a 100GB file using only a few KB of memory.

# Use a LIST when:
# 1. You need random access: items[42]
# 2. You need to iterate multiple times
# 3. You need len(), sorting, or slicing
# 4. The data is small enough to fit in memory

# Key test: can I get away with processing ONE item at a time? → generator
import sys
lst = [x**2 for x in range(10000)]
gen = (x**2 for x in range(10000))
print(f"List: {sys.getsizeof(lst):,} bytes")   # ~85,176 bytes
print(f"Gen:  {sys.getsizeof(gen):,} bytes")   # ~104 bytes


# ── Q3: What does functools.wraps do? Why is it important? ───

# ANSWER:
# Without wraps, a decorator hides the original function's metadata.
# This breaks: help(), docstrings, stack traces, introspection tools,
# FastAPI's route parameter detection, and pytest fixture discovery.
import functools

def bad_decorator(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper

def good_decorator(func):
    @functools.wraps(func)    # copies __name__, __doc__, __module__, __annotations__
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper

@bad_decorator
def my_func():
    """Does something important."""
    pass

@good_decorator
def my_func2():
    """Does something important."""
    pass

print(my_func.__name__)    # 'wrapper'   ← WRONG — hides identity
print(my_func.__doc__)     # None        ← docstring lost

print(my_func2.__name__)   # 'my_func2' ← correct
print(my_func2.__doc__)    # 'Does something important.' ← preserved

# FastAPI specifically reads __name__ and type annotations from route functions.
# If you wrap a FastAPI route with a decorator without @wraps, it breaks.


# ── Q4: @property vs regular method ─────────────────────────

# ANSWER:
# @property lets you define computed attributes that look like regular
# attribute access (no parentheses). The caller doesn't know or care
# whether it's stored data or computed on the fly.

class Rectangle:
    def __init__(self, w, h):
        self.width = w
        self.height = h

    @property
    def area(self):             # called as rect.area — no ()
        return self.width * self.height

    def compute_area(self):     # called as rect.compute_area() — with ()
        return self.width * self.height

r = Rectangle(4, 5)
print(r.area)           # 20 — looks like an attribute
print(r.compute_area()) # 20 — looks like a method

# Use @property for:
# - Values derived from other attributes (area, full_name, is_expired)
# - Attributes that should validate on assignment (@setter)
# - Computed values you want to expose without breaking encapsulation
#
# If computing is expensive, consider caching instead of @property.
# Use a method when: it has side effects, takes arguments, or is expensive.


# ── Q5: Mutable default argument bug — why does it happen? ───

# ANSWER:
# Default argument values are evaluated ONCE when the function is
# defined — not on each call. So a mutable default (list, dict, set)
# is SHARED across all calls that don't pass that argument.

def broken(item, lst=[]):    # lst is created ONCE at definition time
    lst.append(item)
    return lst

print(broken(1))   # [1]        ← OK
print(broken(2))   # [1, 2]     ← BUG: same list persists!
print(broken(3))   # [1, 2, 3]  ← BUG: still the same list!

# Fix: use None as sentinel and create inside the function
def fixed(item, lst=None):
    if lst is None:
        lst = []         # new list created fresh on EACH call
    lst.append(item)
    return lst

print(fixed(1))   # [1]
print(fixed(2))   # [2] ← correct, independent list

# This applies to ALL mutable defaults: [], {}, set(), custom objects
# Immutable defaults (int, str, tuple, None) are safe.


# ── Q6: Python MRO — what is it and why does it matter? ──────

# ANSWER:
# MRO = Method Resolution Order — the order Python searches for a
# method in an inheritance chain. Relevant in multiple inheritance.
# Python uses the C3 linearization algorithm.

class A:
    def method(self): return "A"

class B(A):
    def method(self): return "B"

class C(A):
    def method(self): return "C"

class D(B, C):    # inherits from both B and C
    pass

d = D()
print(d.method())         # "B" — B comes before C in D(B, C)
print(D.__mro__)          # (D, B, C, A, object)

# MRO guarantees:
# 1. A class is always checked before its parents
# 2. Left-to-right order of base classes is respected
# 3. Each class appears only once

# super() follows MRO, not just the direct parent:
class E(B, C):
    def method(self):
        return f"E → {super().method()}"   # calls B.method() (next in MRO)

print(E().method())   # E → B


# ── Q7: @dataclass vs regular class — when to choose? ────────

# ANSWER:
from dataclasses import dataclass

# Use @dataclass when:
# - The class is mainly a data container (record, DTO, config, value object)
# - You want auto-generated __init__, __repr__, __eq__
# - You want frozen=True for immutable value objects

@dataclass
class Config:
    host: str
    port: int = 5432
    debug: bool = False

# Use regular class when:
# - You have complex __init__ logic
# - You need custom equality semantics
# - You have many methods (it's more of a service than a data bag)
# - You're implementing a rich domain model

# @dataclass IS a regular class — it just auto-generates boilerplate.
# FastAPI uses Pydantic BaseModel instead (similar concept but with
# runtime validation, which @dataclass doesn't provide).


# ── Q8: What does `yield from` do? ───────────────────────────

# ANSWER:
# `yield from iterable` is equivalent to `for item in iterable: yield item`
# but it's cleaner and also correctly handles the two-way send/throw protocol.

def flatten(nested):
    for item in nested:
        if isinstance(item, list):
            yield from flatten(item)   # delegate to recursive call
        else:
            yield item

print(list(flatten([1, [2, [3, 4]], 5])))   # [1, 2, 3, 4, 5]

# Equivalent but verbose:
def flatten_verbose(nested):
    for item in nested:
        if isinstance(item, list):
            for sub in flatten_verbose(item):   # manually relay each item
                yield sub
        else:
            yield item
