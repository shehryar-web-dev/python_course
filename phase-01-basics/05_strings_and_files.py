# ============================================================
# PHASE 1 — LESSON 5: Strings & File I/O
# ============================================================
import json
import os


# ── 1. STRINGS ───────────────────────────────────────────────
# Strings are immutable in Python (same as JS)
# Single quotes and double quotes are identical — your choice

text = "Hello, World!"
text2 = 'Hello, World!'
multiline = """
This spans
multiple lines.
"""

# Common string methods
print("hello".upper())           # HELLO
print("HELLO".lower())           # hello
print("  hello  ".strip())       # "hello"  (JS: .trim())
print("  hello  ".lstrip())      # "hello  " — strip left only
print("  hello  ".rstrip())      # "  hello" — strip right only
print("hello".replace("l", "r")) # "herro"
print("hello".startswith("hel")) # True
print("hello".endswith("lo"))    # True
print("hello".find("ll"))        # 2  (JS: .indexOf())  — -1 if not found
print("hello world".split())     # ["hello", "world"]  — splits on whitespace
print("a,b,c".split(","))        # ["a", "b", "c"]
print(",".join(["a", "b", "c"])) # "a,b,c"  — opposite of split

# Contains check
print("ello" in "hello")         # True  (JS: .includes())

# f-strings (detailed)
name = "Alice"
score = 98.5

print(f"Name: {name}")
print(f"Score: {score:.1f}")      # 98.5  — 1 decimal
print(f"Score: {score:06.1f}")    # 0098.5 — pad to width 6 with zeros
print(f"Int: {1000000:,}")        # 1,000,000 — thousands separator
print(f"Hex: {255:#x}")           # 0xff
print(f"Debug: {name=}")          # name='Alice'  — great for debugging

# String multiplication
print("-" * 40)   # ----------------------------------------
print("ha" * 3)   # hahaha

# Count and index
sentence = "the cat sat on the mat"
print(sentence.count("at"))         # 3
print(sentence.index("cat"))        # 4  — raises ValueError if not found

# Case methods
print("hello world".title())       # Hello World
print("hello world".capitalize())  # Hello world


# ── 2. FILE I/O ──────────────────────────────────────────────
# The 'with' statement auto-closes the file — always use it
# modes: "r" read, "w" write (overwrite), "a" append, "rb"/"wb" binary

# Write a file
with open("sample.txt", "w") as f:
    f.write("Line 1\n")
    f.write("Line 2\n")
    f.write("Line 3\n")

# Read entire file
with open("sample.txt", "r") as f:
    content = f.read()
    print(repr(content))   # 'Line 1\nLine 2\nLine 3\n'

# Read line by line — memory-efficient for large files
with open("sample.txt", "r") as f:
    for line in f:
        print(line.strip())   # strip newline

# Read all lines into a list
with open("sample.txt", "r") as f:
    lines = f.readlines()    # ['Line 1\n', 'Line 2\n', ...]
    lines = [line.strip() for line in lines]  # strip all newlines
    print(lines)

# Append to a file
with open("sample.txt", "a") as f:
    f.write("Line 4\n")


# ── 3. JSON (Python's JSON.parse / JSON.stringify) ───────────
data = {
    "name": "Alice",
    "age": 30,
    "skills": ["Python", "FastAPI"],
    "active": True,
    "score": None
}

# dict → JSON string (JS: JSON.stringify)
json_string = json.dumps(data)
print(json_string)

# Pretty-print JSON
print(json.dumps(data, indent=2))

# JSON string → dict (JS: JSON.parse)
parsed = json.loads(json_string)
print(parsed["name"])   # Alice

# Write JSON to file
with open("data.json", "w") as f:
    json.dump(data, f, indent=2)

# Read JSON from file
with open("data.json", "r") as f:
    loaded = json.load(f)
print(loaded)


# ── 4. FILE PATHS (os module) ────────────────────────────────
# In Phase 3 we use pathlib (more Pythonic), but os is common in older code

print(os.getcwd())                        # current directory (JS: process.cwd())
print(os.path.join("folder", "file.txt")) # cross-platform path join

# Check existence
print(os.path.exists("sample.txt"))       # True
print(os.path.isfile("sample.txt"))       # True
print(os.path.isdir("sample.txt"))        # False

# Path components
path = "/home/user/projects/app/main.py"
print(os.path.dirname(path))    # /home/user/projects/app
print(os.path.basename(path))   # main.py
print(os.path.splitext("main.py"))  # ('main', '.py')

# pathlib (modern, prefer this — think path as an object)
from pathlib import Path

p = Path("sample.txt")
print(p.exists())
print(p.read_text())         # read file in one call
p.write_text("new content") # write file in one call

project_dir = Path(".")
for file in project_dir.glob("*.py"):   # find all .py files
    print(file.name)


# ── CLEANUP ──────────────────────────────────────────────────
# Remove files created in this script
for fname in ["sample.txt", "data.json"]:
    if os.path.exists(fname):
        os.remove(fname)
