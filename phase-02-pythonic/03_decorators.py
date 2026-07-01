# ============================================================
# PHASE 2 — LESSON 3: Decorators
# Python's most powerful meta-programming feature
# FastAPI, pytest, Django — they all use decorators heavily
# ============================================================
import time
import functools


# ── 1. WHAT IS A DECORATOR? ──────────────────────────────────
# A decorator is a function that takes a function and returns
# a new function — it WRAPS the original.
#
# JS equivalent: Higher-order functions, but Python adds syntax sugar.

# Step 1: Understand that functions are objects
def say_hello():
    return "Hello!"

fn = say_hello          # assign function to variable
print(fn())             # call it via variable

# Step 2: A function can return a function
def make_greeter(greeting):
    def greet(name):
        return f"{greeting}, {name}!"
    return greet        # return the inner function

hello = make_greeter("Hello")
hi    = make_greeter("Hi")
print(hello("Alice"))   # Hello, Alice!
print(hi("Bob"))        # Hi, Bob!

# Step 3: A function can take a function AND return a function → decorator
def my_decorator(func):
    def wrapper(*args, **kwargs):
        print(f"Before {func.__name__}")
        result = func(*args, **kwargs)
        print(f"After {func.__name__}")
        return result
    return wrapper

# Apply manually:
def greet(name):
    return f"Hello, {name}!"

greet = my_decorator(greet)   # replace greet with wrapped version
print(greet("Alice"))


# ── 2. THE @ SYNTAX ──────────────────────────────────────────
# @my_decorator above a function is EXACTLY the same as:
# greet = my_decorator(greet)
# It's pure syntax sugar.

@my_decorator
def farewell(name):
    return f"Goodbye, {name}!"

print(farewell("Bob"))


# ── 3. FUNCTOOLS.WRAPS — ALWAYS USE IT ───────────────────────
# Without wraps, the wrapper hides the original function's identity

def bad_decorator(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper

@bad_decorator
def my_func():
    """This is my function."""
    pass

print(my_func.__name__)    # 'wrapper' — WRONG, hides identity
print(my_func.__doc__)     # None — docstring lost

# With functools.wraps, metadata is preserved:
def good_decorator(func):
    @functools.wraps(func)       # copies __name__, __doc__, etc.
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper

@good_decorator
def my_func2():
    """This is my function."""
    pass

print(my_func2.__name__)   # 'my_func2' — correct
print(my_func2.__doc__)    # 'This is my function.' — preserved


# ── 4. PRACTICAL DECORATORS ──────────────────────────────────

# Timer decorator — measure execution time
def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"{func.__name__} took {elapsed:.4f}s")
        return result
    return wrapper

@timer
def slow_operation(n):
    return sum(range(n))

slow_operation(1_000_000)


# Logger decorator — log function calls and return values
def log_calls(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        args_repr = [repr(a) for a in args]
        kwargs_repr = [f"{k}={v!r}" for k, v in kwargs.items()]
        signature = ", ".join(args_repr + kwargs_repr)
        print(f"Calling {func.__name__}({signature})")
        result = func(*args, **kwargs)
        print(f"{func.__name__} returned {result!r}")
        return result
    return wrapper

@log_calls
def add(a, b):
    return a + b

add(3, 4)
add(3, b=4)


# ── 5. DECORATORS WITH ARGUMENTS ─────────────────────────────
# To pass args to a decorator, you need THREE levels of nesting.
# The outermost function captures the decorator args.

def repeat(times):               # level 1: accepts decorator arg
    def decorator(func):         # level 2: the actual decorator
        @functools.wraps(func)
        def wrapper(*args, **kwargs):   # level 3: wraps the function
            for _ in range(times):
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator

@repeat(times=3)
def say(message):
    print(message)

say("Hello!")   # prints Hello! three times


# Retry decorator — useful for flaky network calls
def retry(times=3, exceptions=(Exception,), delay=0):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == times:
                        raise
                    print(f"Attempt {attempt} failed: {e}. Retrying...")
                    if delay:
                        time.sleep(delay)
        return wrapper
    return decorator

@retry(times=3, exceptions=(ValueError,))
def unreliable():
    import random
    if random.random() < 0.7:
        raise ValueError("Random failure!")
    return "Success!"

try:
    print(unreliable())
except ValueError:
    print("All retries failed.")


# ── 6. STACKING DECORATORS ───────────────────────────────────
# Multiple decorators apply bottom-up

@timer
@log_calls
def multiply(a, b):
    return a * b

# Equivalent to: timer(log_calls(multiply))
# log_calls wraps multiply first, then timer wraps that
multiply(3, 4)


# ── 7. BUILT-IN DECORATORS ───────────────────────────────────

class Circle:
    def __init__(self, radius):
        self._radius = radius

    @property                      # getter — access as attribute, not method()
    def radius(self):
        return self._radius

    @radius.setter                 # setter — validate on assignment
    def radius(self, value):
        if value < 0:
            raise ValueError("Radius cannot be negative")
        self._radius = value

    @property
    def area(self):
        import math
        return round(math.pi * self._radius ** 2, 2)

    @staticmethod                  # no self/cls — pure utility function
    def is_valid_radius(r):
        return r > 0

    @classmethod                   # cls instead of self — factory methods
    def unit(cls):
        return cls(radius=1)

c = Circle(5)
print(c.radius)    # 5    — looks like attribute, calls @property getter
c.radius = 10      # calls @radius.setter
print(c.area)      # 314.16
print(Circle.is_valid_radius(-1))   # False
unit_circle = Circle.unit()
print(unit_circle.radius)           # 1


# ── 8. CLASS DECORATORS ──────────────────────────────────────
# A decorator can also be a class that implements __call__

class Cache:
    """Caches function results (like functools.lru_cache)."""

    def __init__(self, func):
        functools.update_wrapper(self, func)
        self.func = func
        self._cache = {}

    def __call__(self, *args):
        if args not in self._cache:
            self._cache[args] = self.func(*args)
        return self._cache[args]

@Cache
def expensive(n):
    print(f"  computing fib({n})")
    if n < 2:
        return n
    return expensive(n - 1) + expensive(n - 2)

print(expensive(10))   # computes once per unique n, then uses cache
print(expensive(10))   # instant — from cache

# Python's built-in cache decorators (use these in production):
from functools import lru_cache, cache

@lru_cache(maxsize=128)     # caches last 128 unique calls
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

print(fib(50))   # instant even for large n
