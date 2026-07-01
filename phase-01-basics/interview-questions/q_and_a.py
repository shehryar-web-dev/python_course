# ============================================================
# PHASE 1 — Interview Questions & Answers
# Read the question, answer mentally, then read the answer below.
# ============================================================


# ── Q1: What is the difference between a list and a tuple? ───
# When would you choose one over the other?

# ANSWER:
# Both are ordered sequences. The critical difference:
#   list   → mutable   (can change after creation)
#   tuple  → immutable (cannot change after creation)

my_list  = [1, 2, 3]
my_tuple = (1, 2, 3)

my_list[0]  = 99    # ✅ allowed
# my_tuple[0] = 99  # ❌ TypeError

# When to use tuple:
# 1. Fixed data that should not change: (lat, lng), (width, height), RGB(255, 0, 0)
# 2. Dict keys — tuples are hashable, lists are NOT
location = {(40.7, -74.0): "New York"}  # tuple as key ✅
# {[40.7, -74.0]: "New York"}           # list as key  ❌ TypeError

# 3. Returning multiple values from a function (Python unpacks it automatically)
def min_max(nums):
    return min(nums), max(nums)   # returns a tuple

lo, hi = min_max([3, 1, 4, 1, 5])
print(f"min={lo}, max={hi}")

# 4. Tuples are slightly faster and use less memory than lists


# ── Q2: How does Python handle type coercion vs JavaScript? ──

# ANSWER:
# JS is weakly typed — it silently coerces types:
#   "5" + 5   → "55"   (string wins in JS)
#   "5" - 2   → 3      (JS converts to number)
#   "5" == 5  → true   (== coerces in JS)
#
# Python is strongly typed — it NEVER silently coerces:
try:
    result = "5" + 5
except TypeError as e:
    print(f"TypeError: {e}")   # can only concatenate str (not "int") to str

# You must convert explicitly:
print("5" + str(5))   # "55"
print(int("5") + 5)   # 10

# Python's == does NOT coerce types either:
print("5" == 5)    # False — different types, always False in Python
print(5 == 5.0)    # True  — int and float comparison is allowed (numeric)


# ── Q3: What happens here — what is `a` after this? ──────────
# a = [1, 2, 3]; b = a; b.append(4) — what is a?

a = [1, 2, 3]
b = a           # b points to the SAME list object, not a copy
b.append(4)

print(a)        # [1, 2, 3, 4] — a is mutated too!
print(b)        # [1, 2, 3, 4] — same object
print(a is b)   # True — they are the SAME object in memory

# WHY: Python variables are references (pointers), not value copies.
# Same concept as JS: let a = [1,2,3]; let b = a; b.push(4); console.log(a)

# To make a copy:
c = a.copy()       # shallow copy — safe for flat lists
d = a[:]           # slice copy — same thing
import copy
e = copy.deepcopy(a)  # deep copy — safe for nested lists

c.append(99)
print(a)   # unchanged — c is a separate list


# ── Q4: What is the difference between == and is? ───────────

# ANSWER:
# ==   checks VALUE equality (calls __eq__)
# is   checks IDENTITY — are they the SAME object in memory? (like JS ===)

a = [1, 2, 3]
b = [1, 2, 3]
c = a

print(a == b)   # True  — same value
print(a is b)   # False — different objects
print(a is c)   # True  — same object (c = a assigned the same reference)

# Python caches small integers (-5 to 256) and short strings
# so these may be True due to caching, but DO NOT rely on it:
x = 42
y = 42
print(x is y)     # True (cached) — but this is an implementation detail

# RULE: Use == for value comparison ALWAYS
#       Use `is` ONLY for None checks:
value = None
if value is None:    # ✅ correct and idiomatic
    print("Nothing here")
if value == None:    # ⚠️ works but not idiomatic — avoid


# ── Q5: What are falsy values in Python? ─────────────────────

# ANSWER:
# Falsy = evaluates to False in a boolean context
falsy_values = [False, None, 0, 0.0, 0j, "", [], {}, set(), ()]
for v in falsy_values:
    print(f"bool({v!r}) = {bool(v)}")

# JS comparison:
# JS falsy: false, null, undefined, 0, NaN, ""
# Python falsy: same idea, but NO undefined, NaN, or -0
# Python-specific: empty containers [] {} set() () are falsy

# Custom objects can define __bool__:
class AlwaysFalse:
    def __bool__(self):
        return False

obj = AlwaysFalse()
print(bool(obj))   # False
if not obj:
    print("This object is falsy")


# ── Q6: What does // mean in Python? ─────────────────────────

# ANSWER:
# // is INTEGER DIVISION (floor division) — NOT a comment!
print(10 // 3)    # 3    (discard remainder)
print(10 / 3)     # 3.333...  (true division — always float)
print(-7 // 2)    # -4   (floors toward negative infinity)

# JS equivalent: Math.floor(10 / 3)
# This trips up JS developers — remember: # is the comment character


# ── Q7: What is enumerate() and when do you use it? ──────────

# ANSWER:
# enumerate() adds a counter to any iterable.
# Use it whenever you need BOTH the index AND the value.

fruits = ["apple", "banana", "cherry"]

# Bad (JS-style C-for-loop in Python):
for i in range(len(fruits)):
    print(i, fruits[i])   # works, but not Pythonic

# Good:
for i, fruit in enumerate(fruits):
    print(i, fruit)

for i, fruit in enumerate(fruits, start=1):   # start at 1
    print(f"{i}. {fruit}")


# ── Q8: dict.get("key") vs dict["key"] — what's different? ──

# ANSWER:
# dict["key"]      → raises KeyError if key doesn't exist
# dict.get("key")  → returns None (or a default) if key doesn't exist

config = {"host": "localhost", "port": 5432}

# Raises KeyError:
try:
    db = config["database"]
except KeyError:
    print("KeyError — key not found")

# Safe access:
db = config.get("database")          # None
db = config.get("database", "mydb")  # "mydb" — default value
print(db)

# When to use which:
# dict["key"]      → when the key MUST exist (absence is a bug)
# dict.get("key")  → when the key is optional (common in API responses)
