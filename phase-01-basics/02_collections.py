# ============================================================
# PHASE 1 — LESSON 2: Collections
# list, tuple, dict, set — Python's core data structures
# ============================================================


# ── 1. LIST (like JS Array) ──────────────────────────────────
# Ordered, mutable, allows duplicates

fruits = ["apple", "banana", "cherry"]
mixed = [1, "hello", True, None, [1, 2]]  # can mix types (like JS)

# Indexing
print(fruits[0])     # "apple"   — first element
print(fruits[-1])    # "cherry"  — last element (no fruits[fruits.length-1])
print(fruits[-2])    # "banana"  — second from last

# Slicing — Python's killer feature, no JS equivalent
# list[start:stop:step]  — stop is exclusive
numbers = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
print(numbers[2:5])    # [2, 3, 4]
print(numbers[:3])     # [0, 1, 2]   — from beginning
print(numbers[7:])     # [7, 8, 9]   — to end
print(numbers[::2])    # [0, 2, 4, 6, 8]   — every 2nd
print(numbers[::-1])   # [9, 8, ..., 0]    — reversed

# Mutation methods (similar to JS)
fruits.append("mango")          # push to end   (JS: push)
fruits.insert(1, "blueberry")   # insert at index
fruits.pop()                     # remove & return last (JS: pop)
fruits.pop(0)                    # remove & return at index (JS: splice)
fruits.remove("banana")         # remove first occurrence by value
fruits.extend(["fig", "grape"]) # add multiple (JS: push(...arr) or concat)
print(fruits)

# Common operations
print(len(fruits))                # length (JS: .length)
print("apple" in fruits)         # membership check (JS: includes())
print(fruits.index("apple"))     # find index (JS: indexOf())  — raises if not found
print(fruits.count("apple"))     # count occurrences
fruits.sort()                    # in-place sort (JS: .sort())
fruits.reverse()                 # in-place reverse
sorted_copy = sorted(fruits)     # returns new sorted list (non-mutating)
print(sorted_copy)

# Unpacking (like JS destructuring)
a, b, c = [1, 2, 3]
print(a, b, c)   # 1 2 3

first, *rest = [1, 2, 3, 4, 5]   # rest params equivalent
print(first)   # 1
print(rest)    # [2, 3, 4, 5]

first, *middle, last = [1, 2, 3, 4, 5]
print(first, middle, last)   # 1 [2, 3, 4] 5


# ── 2. TUPLE — immutable list ────────────────────────────────
# Like a frozen array — no direct JS equivalent
# Use when data should NOT change: coordinates, RGB, DB records

point = (10, 20)
rgb = (255, 128, 0)
single = (42,)          # trailing comma required for single-element tuple
also_tuple = 1, 2, 3   # parentheses optional!

print(point[0])         # 10
# point[0] = 99        # TypeError — tuples are immutable

# Tuples are faster than lists and signal "this data is fixed"
# Common: function returning multiple values
def get_dimensions():
    return 1920, 1080   # returns a tuple

width, height = get_dimensions()   # unpack on use
print(width, height)


# ── 3. DICT (like JS Object / Map) ──────────────────────────
# Key-value pairs, ordered (Python 3.7+), mutable

user = {
    "name": "Alice",
    "age": 30,
    "email": "alice@example.com"
}

# Access
print(user["name"])           # "Alice"  — KeyError if missing
print(user.get("age"))        # 30       — returns None if missing (no crash)
print(user.get("phone", "N/A"))  # "N/A" — default value if missing

# Mutation
user["city"] = "Berlin"       # add or update
del user["email"]             # delete key
popped = user.pop("age")      # remove & return

# Iteration
for key in user:              # iterates keys (like JS for...in)
    print(key)

for key, value in user.items():   # like JS Object.entries()
    print(f"{key}: {value}")

print(list(user.keys()))      # JS: Object.keys()
print(list(user.values()))    # JS: Object.values()

# Merge dicts
defaults = {"theme": "light", "lang": "en"}
overrides = {"lang": "de", "font": "mono"}

# Python 3.9+:
merged = defaults | overrides          # {theme: light, lang: de, font: mono}
# Python 3.5+:
merged2 = {**defaults, **overrides}   # spread operator equivalent
print(merged)

# Check membership
print("name" in user)         # True — checks keys (JS: 'name' in obj)
print("Alice" in user)        # False — 'in' checks keys, not values

# Nested dicts
config = {
    "database": {"host": "localhost", "port": 5432},
    "redis": {"host": "localhost", "port": 6379}
}
print(config["database"]["port"])   # 5432

# dict() constructor — alternative syntax
settings = dict(debug=True, version="1.0", host="0.0.0.0")
print(settings)


# ── 4. SET — unique unordered values ─────────────────────────
# Like JS Set — deduplicated, no order guaranteed

tags = {"python", "api", "backend", "python"}  # duplicate removed
print(tags)   # {'python', 'api', 'backend'}

tags.add("fastapi")
tags.remove("api")        # KeyError if not found
tags.discard("missing")   # safe — no error if not found

print("python" in tags)   # fast O(1) lookup — better than list for this

# Set operations — unique to sets, very useful
a = {1, 2, 3, 4}
b = {3, 4, 5, 6}
print(a | b)   # {1,2,3,4,5,6}  — union
print(a & b)   # {3,4}          — intersection
print(a - b)   # {1,2}          — difference (in a but not b)
print(a ^ b)   # {1,2,5,6}      — symmetric difference

# Convert list to set to deduplicate
names = ["alice", "bob", "alice", "charlie", "bob"]
unique_names = list(set(names))
print(unique_names)


# ── 5. CHOOSING THE RIGHT COLLECTION ─────────────────────────
# list   → ordered, mutable, may have duplicates         → use most often
# tuple  → ordered, immutable, fixed data                → return values, dict keys
# dict   → key-value lookup, ordered                     → configs, records, caches
# set    → unique values, fast membership testing        → dedup, tags, permissions
