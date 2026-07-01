# ============================================================
# PHASE 1 — LESSON 1: Syntax & Types
# Node.js developer's guide to Python syntax
# ============================================================
# Run this file: python 01_syntax_and_types.py
# ============================================================


# ── 1. VARIABLES ─────────────────────────────────────────────
# JS:  let name = "Alice";  const age = 30;
# PY:  No let/const/var — just assign directly.
#      Python uses indentation (4 spaces) instead of {} for blocks.

name = "Alice"
age = 30
pi = 3.14
is_active = True      # True/False (capital T/F, not true/false)
nothing = None        # None (not null, not undefined)

print(name, age, pi, is_active, nothing)


# ── 2. F-STRINGS (template literals) ─────────────────────────
# JS:  `Hello ${name}, you are ${age} years old`
# PY:  f"Hello {name}, you are {age} years old"

greeting = f"Hello {name}, you are {age} years old"
print(greeting)

# Expressions inside f-strings (same concept as JS template literals)
print(f"In 10 years: {age + 10}")
print(f"Uppercase: {name.upper()}")
print(f"Pi to 2 decimals: {pi:.2f}")   # format spec — no JS equivalent


# ── 3. TYPE SYSTEM ───────────────────────────────────────────
# Python is STRONGLY typed — no silent coercion like JS
# JS:  "5" + 5  → "55"   (string wins)
# PY:  "5" + 5  → TypeError: can only concatenate str (not "int") to str

x = 42
y = "hello"
print(type(x))   # <class 'int'>
print(type(y))   # <class 'str'>

# Explicit conversion (no auto-coercion)
print("Value: " + str(x))   # must convert manually
print(int("42") + 1)        # string → int
print(float("3.14") + 0)    # string → float

# isinstance() — like JS typeof but checks inheritance too
print(isinstance(x, int))    # True
print(isinstance(x, float))  # False
print(isinstance(x, (int, float)))  # True — checks multiple types


# ── 4. EQUALITY ─────────────────────────────────────────────
# Python has == and is.  No === (Python doesn't coerce, so == is safe)
# JS:  ==  coerces types;  === checks type + value
# PY:  ==  checks value;   is  checks identity (same object in memory)

a = [1, 2, 3]
b = [1, 2, 3]
c = a

print(a == b)   # True  — same value
print(a is b)   # False — different objects in memory
print(a is c)   # True  — same object (c points to a)

# Use == for value comparison always
# Use is ONLY for None checks: if x is None:
x = None
print(x is None)    # ✅ Pythonic
print(x == None)    # works but not idiomatic


# ── 5. COMMENTS ─────────────────────────────────────────────
# JS:  // single line    /* multi-line */
# PY:  # single line only

# Multi-line strings (triple quotes) are NOT comments but used as docstrings:
"""
This is a docstring — used for documentation.
Not a comment, but has similar visual appearance.
"""

# ── 6. PRINTING & INPUT ─────────────────────────────────────
# JS:  console.log(a, b, c)
# PY:  print(a, b, c)         — space-separated by default

print("one", "two", "three")            # one two three
print("one", "two", "three", sep=", ")  # one, two, three
print("no newline", end="")             # no trailing newline
print(" ← see?")

# User input (always returns a string)
# user_age = input("Enter your age: ")  # commented out — would block script
# user_age = int(user_age)              # convert to int explicitly


# ── 7. ARITHMETIC ────────────────────────────────────────────
print(10 + 3)    # 13
print(10 - 3)    # 7
print(10 * 3)    # 30
print(10 / 3)    # 3.3333... — always float in Python 3
print(10 // 3)   # 3         — integer division (JS: Math.floor(10/3))
print(10 % 3)    # 1         — modulo
print(10 ** 3)   # 1000      — exponentiation (JS: 10 ** 3 also works now)

# JS gotcha: in Python, // is integer division, NOT a comment!
result = 10 // 3   # this is NOT a comment, it's integer division
print(result)      # 3


# ── 8. BOOLEAN OPERATORS ─────────────────────────────────────
# JS:  &&   ||   !
# PY:  and  or   not  (English words, not symbols)

print(True and False)   # False
print(True or False)    # True
print(not True)         # False

# Truthiness — similar to JS but with Python-specific rules
# Falsy in Python: False, None, 0, 0.0, "", [], {}, set()
# Truthy: everything else

print(bool(0))       # False
print(bool(""))      # False
print(bool([]))      # False
print(bool(None))    # False
print(bool("hi"))    # True
print(bool([1]))     # True

# Short-circuit evaluation works the same as JS
name = None
display = name or "Anonymous"   # same as JS: name || "Anonymous"
print(display)   # Anonymous

# Walrus operator := (Python 3.8+) — assign inside expression
import re
if match := re.search(r"\d+", "abc123"):
    print(f"Found number: {match.group()}")   # Found number: 123
