# ============================================================
# PHASE 2 — LESSON 1: Comprehensions
# The most Python-specific feature you'll write every single day
# ============================================================


# ── 1. LIST COMPREHENSION ────────────────────────────────────
# Syntax: [expression for item in iterable if condition]
#
# JS equivalent:  array.map(...).filter(...)
# But in Python, one comprehension replaces BOTH map AND filter

numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

# Basic map (transform every element)
# JS:  numbers.map(x => x * 2)
doubled = [x * 2 for x in numbers]
print(doubled)   # [2, 4, 6, 8, 10, 12, 14, 16, 18, 20]

# Basic filter (keep only some elements)
# JS:  numbers.filter(x => x % 2 === 0)
evens = [x for x in numbers if x % 2 == 0]
print(evens)   # [2, 4, 6, 8, 10]

# Map + Filter combined — this replaces numbers.filter(...).map(...)
# Doubled value, but only for even numbers
even_doubled = [x * 2 for x in numbers if x % 2 == 0]
print(even_doubled)   # [4, 8, 12, 16, 20]

# Transform strings
words = ["hello", "world", "python", "is", "great"]
upper = [w.upper() for w in words]
lengths = [len(w) for w in words]
long_words = [w for w in words if len(w) > 4]
print(upper)
print(lengths)
print(long_words)

# Comprehension with conditional expression (ternary)
labels = ["even" if x % 2 == 0 else "odd" for x in range(1, 6)]
print(labels)   # ['odd', 'even', 'odd', 'even', 'odd']

# Nested loop in comprehension (flattening)
matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]

# JS equivalent: matrix.flat() or matrix.flatMap(row => row)
flat = [num for row in matrix for num in row]
print(flat)   # [1, 2, 3, 4, 5, 6, 7, 8, 9]

# Generate coordinate pairs
coords = [(x, y) for x in range(3) for y in range(3)]
print(coords)   # [(0,0), (0,1), (0,2), (1,0), ...]


# ── 2. DICT COMPREHENSION ────────────────────────────────────
# Syntax: {key_expr: value_expr for item in iterable if condition}

# JS:  Object.fromEntries(arr.map(([k,v]) => [k, transform(v)]))
# In Python this is clean and readable

fruits = ["apple", "banana", "cherry"]

# Map words to their lengths
word_lengths = {word: len(word) for word in fruits}
print(word_lengths)   # {'apple': 5, 'banana': 6, 'cherry': 6}

# Invert a dictionary (swap keys and values)
original = {"a": 1, "b": 2, "c": 3}
inverted = {v: k for k, v in original.items()}
print(inverted)   # {1: 'a', 2: 'b', 3: 'c'}

# Filter a dict — keep only high scorers
scores = {"Alice": 92, "Bob": 74, "Charlie": 88, "Dave": 61}
top_scorers = {name: score for name, score in scores.items() if score >= 80}
print(top_scorers)   # {'Alice': 92, 'Charlie': 88}

# Square numbers — create lookup table
squares = {n: n**2 for n in range(1, 11)}
print(squares)   # {1: 1, 2: 4, 3: 9, ..., 10: 100}

# From two parallel lists (zip + dict comprehension)
keys   = ["name", "age", "city"]
values = ["Alice", 30, "Berlin"]
record = {k: v for k, v in zip(keys, values)}
print(record)   # {'name': 'Alice', 'age': 30, 'city': 'Berlin'}


# ── 3. SET COMPREHENSION ─────────────────────────────────────
# Syntax: {expression for item in iterable if condition}
# Note: uses {} like dict but NO colon — it's a set

emails = [
    "alice@gmail.com",
    "bob@yahoo.com",
    "charlie@gmail.com",
    "dave@hotmail.com",
    "eve@gmail.com",
]

# Extract unique email domains
domains = {email.split("@")[1] for email in emails}
print(domains)   # {'gmail.com', 'yahoo.com', 'hotmail.com'}

# Unique lengths
words = ["cat", "dog", "elephant", "ant", "bee"]
unique_lengths = {len(w) for w in words}
print(unique_lengths)   # {3, 8} — only unique lengths


# ── 4. GENERATOR EXPRESSIONS ─────────────────────────────────
# Syntax: (expression for item in iterable if condition)
# Like a list comprehension but LAZY — computes values one at a time
# Use when you don't need all values in memory at once

# List comprehension — creates ALL items in memory immediately
squares_list = [x**2 for x in range(1_000_000)]     # uses ~8MB of RAM

# Generator expression — creates items one at a time, O(1) memory
squares_gen = (x**2 for x in range(1_000_000))       # uses almost nothing

# You can pass a generator directly to functions that accept iterables
total = sum(x**2 for x in range(1000))           # no [] needed!
largest = max(len(w) for w in words)
has_long = any(len(w) > 5 for w in words)

print(total, largest, has_long)

# When to use list vs generator:
# - Need to index elements    → list  (generators don't support [i])
# - Need to reuse the values  → list  (generators are consumed once)
# - Just summing/counting/any → generator (faster, less memory)
# - Processing huge datasets  → generator (can't fit in memory)


# ── 5. NESTED COMPREHENSIONS (use sparingly) ─────────────────
# Comprehensions can be nested, but readability degrades fast
# Rule: if it needs a comment to understand, break it into a loop

# Transpose a matrix — reasonable nesting
matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
transposed = [[row[i] for row in matrix] for i in range(3)]
print(transposed)   # [[1,4,7],[2,5,8],[3,6,9]]

# 3-level nesting — too complex, use a loop instead
# flat_filtered = [cell for row in matrix for cell in row if cell % 2 == 0]
# This is the limit of readable comprehensions


# ── 6. PRACTICAL PATTERNS ────────────────────────────────────

# Parse and transform API response data — real-world pattern
api_response = [
    {"id": 1, "name": "  Alice ", "age": 30, "active": True},
    {"id": 2, "name": "BOB",      "age": 25, "active": False},
    {"id": 3, "name": "charlie",  "age": 35, "active": True},
]

# Clean and filter in one step
active_users = [
    {"id": u["id"], "name": u["name"].strip().title()}
    for u in api_response
    if u["active"]
]
print(active_users)
# [{'id': 1, 'name': 'Alice'}, {'id': 3, 'name': 'Charlie'}]

# Group items by a key — a common pattern
from collections import defaultdict

animals = ["cat", "dog", "cow", "crane", "duck", "cobra"]
by_letter = defaultdict(list)
for animal in animals:
    by_letter[animal[0]].append(animal)

# Same with comprehension (but defaultdict loop is cleaner here)
by_letter_comp = {
    letter: [a for a in animals if a[0] == letter]
    for letter in {a[0] for a in animals}
}
print(dict(by_letter))
