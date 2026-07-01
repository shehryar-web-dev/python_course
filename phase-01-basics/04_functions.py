# ============================================================
# PHASE 1 — LESSON 4: Functions
# ============================================================


# ── 1. BASIC FUNCTIONS ───────────────────────────────────────
# JS:  function greet(name) { return `Hello ${name}`; }
# PY:  def greet(name):  return f"Hello {name}"

def greet(name):
    return f"Hello {name}"

print(greet("Alice"))

# No return = returns None (same as JS returning undefined)
def say_hi():
    print("Hi!")   # no return

result = say_hi()
print(result)   # None


# ── 2. DEFAULT ARGUMENTS ─────────────────────────────────────
# JS:  function greet(name, greeting = "Hello") { }
# PY:  def greet(name, greeting="Hello"):  — identical concept

def greet(name, greeting="Hello"):
    return f"{greeting}, {name}!"

print(greet("Alice"))            # Hello, Alice!
print(greet("Bob", "Hi"))        # Hi, Bob!
print(greet("Charlie", greeting="Hey"))  # Hey, Charlie!  — keyword arg

# WARNING: Mutable default arguments are a common Python gotcha
# NEVER do this:
def bad_append(item, lst=[]):      # lst is shared across ALL calls!
    lst.append(item)
    return lst

print(bad_append(1))   # [1]
print(bad_append(2))   # [1, 2] — BUG! lst persists between calls

# Always use None and create inside:
def good_append(item, lst=None):
    if lst is None:
        lst = []
    lst.append(item)
    return lst

print(good_append(1))   # [1]
print(good_append(2))   # [2] — correct, fresh list each time


# ── 3. *ARGS AND **KWARGS ────────────────────────────────────
# JS:  function fn(...args) { }  and  function fn(opts = {}) { }
# PY:  def fn(*args):            and  def fn(**kwargs):

# *args — variable positional arguments (tuple)
def add(*numbers):
    return sum(numbers)

print(add(1, 2))          # 3
print(add(1, 2, 3, 4))   # 10

# **kwargs — variable keyword arguments (dict)
def create_user(**fields):
    print(type(fields))   # <class 'dict'>
    return fields

user = create_user(name="Alice", age=30, email="alice@example.com")
print(user)

# Combined — order must be: positional, *args, keyword, **kwargs
def mixed(required, *args, keyword_only=None, **kwargs):
    print(f"required={required}")
    print(f"args={args}")
    print(f"keyword_only={keyword_only}")
    print(f"kwargs={kwargs}")

mixed("a", "b", "c", keyword_only="kw", extra1="x", extra2="y")

# Spread / unpack when calling (like JS spread)
nums = [1, 2, 3]
print(add(*nums))     # unpack list into positional args

config = {"name": "Alice", "age": 30}
print(create_user(**config))   # unpack dict into keyword args


# ── 4. KEYWORD-ONLY ARGUMENTS ────────────────────────────────
# Force callers to use keyword syntax — no JS equivalent

def connect(host, port, *, timeout=30, retries=3):
    # * means: everything after must be keyword-only
    print(f"Connecting to {host}:{port} (timeout={timeout}, retries={retries})")

connect("localhost", 5432)                    # uses defaults
connect("localhost", 5432, timeout=60)        # keyword required
# connect("localhost", 5432, 60)             # TypeError — timeout must be keyword


# ── 5. LAMBDA FUNCTIONS ──────────────────────────────────────
# JS:  const double = (x) => x * 2;
# PY:  double = lambda x: x * 2

double = lambda x: x * 2
add_two = lambda x, y: x + y

print(double(5))       # 10
print(add_two(3, 4))   # 7

# In practice, lambdas are used inline with map/filter/sorted
names = ["Charlie", "Alice", "Bob"]
sorted_names = sorted(names, key=lambda n: n.lower())
print(sorted_names)   # ['Alice', 'Bob', 'Charlie']

users = [{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}]
sorted_users = sorted(users, key=lambda u: u["age"])
print(sorted_users)


# ── 6. HIGHER-ORDER FUNCTIONS ────────────────────────────────
numbers = [1, 2, 3, 4, 5, 6]

# map() — like JS .map()  (returns iterator, wrap in list to see)
doubled = list(map(lambda x: x * 2, numbers))
print(doubled)   # [2, 4, 6, 8, 10, 12]

# filter() — like JS .filter()
evens = list(filter(lambda x: x % 2 == 0, numbers))
print(evens)   # [2, 4, 6]

# In Python, list comprehensions are preferred over map/filter:
doubled_comp = [x * 2 for x in numbers]           # more Pythonic
evens_comp   = [x for x in numbers if x % 2 == 0] # more Pythonic

# reduce() — like JS .reduce()  (must import)
from functools import reduce
total = reduce(lambda acc, x: acc + x, numbers, 0)
print(total)   # 21


# ── 7. FUNCTIONS ARE FIRST-CLASS ─────────────────────────────
# Same as JS — functions can be passed around, stored in variables

def apply(fn, value):
    return fn(value)

def square(x):
    return x ** 2

print(apply(square, 5))     # 25
print(apply(double, 5))     # 10

# Store functions in a dict (like JS object method patterns)
operations = {
    "double": lambda x: x * 2,
    "square": lambda x: x ** 2,
    "negate": lambda x: -x,
}

op = "square"
print(operations[op](7))    # 49


# ── 8. DOCSTRINGS ────────────────────────────────────────────
# Python's doc format (shows in IDE hover, help(), __doc__ attr)
def calculate_bmi(weight_kg: float, height_m: float) -> float:
    """Calculate Body Mass Index.

    Args:
        weight_kg: Weight in kilograms.
        height_m: Height in meters.

    Returns:
        BMI as a float, rounded to 1 decimal place.
    """
    return round(weight_kg / height_m ** 2, 1)

print(calculate_bmi(70, 1.75))    # 22.9
print(calculate_bmi.__doc__)      # access the docstring


# ── 9. TYPE HINTS (PREVIEW) ─────────────────────────────────
# Python's TypeScript-equivalent — optional but professional
# Not enforced at runtime, used by IDE + type checkers (mypy)

def greet_typed(name: str, age: int) -> str:
    return f"Hello {name}, you are {age}"

# Python 3.10+ union types:
def find_user(user_id: int) -> dict | None:   # returns dict OR None
    if user_id == 1:
        return {"name": "Alice"}
    return None
