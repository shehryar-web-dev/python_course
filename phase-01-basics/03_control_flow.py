# ============================================================
# PHASE 1 — LESSON 3: Control Flow
# ============================================================


# ── 1. IF / ELIF / ELSE ──────────────────────────────────────
# JS:  if (...) { } else if (...) { } else { }
# PY:  if ...:  elif ...:  else:   (no parentheses, no braces, colon required)

score = 85

if score >= 90:
    grade = "A"
elif score >= 80:
    grade = "B"
elif score >= 70:
    grade = "C"
else:
    grade = "F"

print(f"Grade: {grade}")

# Ternary — one-liner conditional
# JS:  score >= 90 ? "pass" : "fail"
# PY:  "pass" if score >= 90 else "fail"
result = "pass" if score >= 60 else "fail"
print(result)


# ── 2. FOR LOOPS ─────────────────────────────────────────────
# Python's for is always "for each" — no C-style for(;;)
# JS:  for (const item of array) { }
# PY:  for item in collection:

fruits = ["apple", "banana", "cherry"]

for fruit in fruits:
    print(fruit)

# range() — generate a sequence of numbers
# JS:  for (let i = 0; i < 5; i++) { }
# PY:  for i in range(5):

for i in range(5):         # 0, 1, 2, 3, 4
    print(i, end=" ")
print()

for i in range(1, 6):     # 1, 2, 3, 4, 5
    print(i, end=" ")
print()

for i in range(0, 10, 2): # 0, 2, 4, 6, 8  (step=2)
    print(i, end=" ")
print()

for i in range(5, 0, -1): # 5, 4, 3, 2, 1  (countdown)
    print(i, end=" ")
print()

# enumerate() — when you need index + value
# JS:  arr.forEach((item, i) => ...)  or  for (const [i, item] of arr.entries())
# PY:  for i, item in enumerate(items):

for i, fruit in enumerate(fruits):
    print(f"{i}: {fruit}")

for i, fruit in enumerate(fruits, start=1):   # start index at 1
    print(f"{i}: {fruit}")

# zip() — iterate multiple collections together
# JS:  arr1.map((item, i) => [item, arr2[i]])
# PY:  zip(list1, list2)

names = ["Alice", "Bob", "Charlie"]
scores = [95, 87, 72]

for name, score in zip(names, scores):
    print(f"{name}: {score}")

# Iterate dict
config = {"host": "localhost", "port": 5432, "db": "myapp"}

for key in config:                   # just keys
    print(key)

for key, value in config.items():    # key-value pairs
    print(f"{key} = {value}")

for value in config.values():        # just values
    print(value)


# ── 3. WHILE LOOPS ──────────────────────────────────────────
count = 0
while count < 5:
    print(count, end=" ")
    count += 1          # no ++ operator in Python! use += 1
print()

# break and continue — same semantics as JS
for i in range(10):
    if i == 3:
        continue    # skip 3
    if i == 7:
        break       # stop at 7
    print(i, end=" ")
print()

# for...else — unique to Python (no JS equivalent)
# The else block runs only if the loop completed WITHOUT a break
for i in range(5):
    if i == 10:
        print("Found 10!")
        break
else:
    print("10 was not found")   # this runs — loop finished normally


# ── 4. MATCH STATEMENT (Python 3.10+) ────────────────────────
# Like JS switch but more powerful — structural pattern matching

status_code = 404

match status_code:
    case 200:
        print("OK")
    case 404:
        print("Not Found")
    case 500:
        print("Server Error")
    case _:              # default case (JS: default:)
        print("Unknown")

# Match with guards
command = "go north"

match command.split():
    case ["go", direction]:
        print(f"Going {direction}")
    case ["pick", "up", item]:
        print(f"Picking up {item}")
    case ["quit"] | ["exit"]:
        print("Goodbye!")
    case _:
        print(f"Unknown command: {command}")

# Match with type patterns
def describe(value):
    match value:
        case int(n) if n > 0:
            return f"positive int: {n}"
        case str(s):
            return f"string: {s}"
        case list():
            return "a list"
        case None:
            return "nothing"
        case _:
            return "something else"

print(describe(42))
print(describe("hello"))
print(describe([1, 2, 3]))
print(describe(None))


# ── 5. LOOP PATTERNS COMMON IN PYTHON ────────────────────────

# Build a filtered/transformed list using a loop
numbers = [1, -2, 3, -4, 5, -6]

# Imperative (avoid in Python):
positives = []
for n in numbers:
    if n > 0:
        positives.append(n)

# Pythonic (preview of comprehensions — next lesson):
positives = [n for n in numbers if n > 0]
print(positives)   # [1, 3, 5]

# any() and all() — functional approach
print(any(n > 0 for n in numbers))    # True — at least one positive?
print(all(n > 0 for n in numbers))    # False — all positive?
