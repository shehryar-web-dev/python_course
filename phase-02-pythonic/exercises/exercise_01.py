# ============================================================
# EXERCISE 1 — Comprehension Rewrite
# ============================================================
# Rewrite each function using a SINGLE comprehension (no loops).
#
# Do NOT use list(), filter(), map() built-ins — use comprehensions.
# ============================================================


# ── Task 1 ───────────────────────────────────────────────────
# Rewrite using a list comprehension.
# Input: list of dicts with "score" key
# Output: list of names where score >= 80, sorted alphabetically

def get_top_scorers_loop(students):
    result = []
    for s in students:
        if s["score"] >= 80:
            result.append(s["name"])
    result.sort()
    return result

def get_top_scorers(students: list[dict]) -> list[str]:
    # YOUR CODE HERE (one line)
    pass


# ── Task 2 ───────────────────────────────────────────────────
# Rewrite using a dict comprehension.
# Input: list of (key, value) tuples
# Output: dict, but only include pairs where value is truthy

def truthy_dict_loop(pairs):
    result = {}
    for k, v in pairs:
        if v:
            result[k] = v
    return result

def truthy_dict(pairs: list[tuple]) -> dict:
    # YOUR CODE HERE (one line)
    pass


# ── Task 3 ───────────────────────────────────────────────────
# Rewrite using a set comprehension.
# Input: list of file paths
# Output: set of unique file extensions (lowercased, without dot)

def unique_extensions_loop(paths):
    result = set()
    for path in paths:
        ext = path.rsplit(".", 1)[-1].lower()
        if "." in path:
            result.add(ext)
    return result

def unique_extensions(paths: list[str]) -> set[str]:
    # YOUR CODE HERE (one line)
    pass


# ── Task 4 ───────────────────────────────────────────────────
# Flatten and filter in one comprehension.
# Input: list of lists of integers
# Output: flat list containing only numbers divisible by 3

def flat_divisible_loop(matrix):
    result = []
    for row in matrix:
        for num in row:
            if num % 3 == 0:
                result.append(num)
    return result

def flat_divisible(matrix: list[list[int]]) -> list[int]:
    # YOUR CODE HERE (one line)
    pass


# ── Tests ────────────────────────────────────────────────────
if __name__ == "__main__":
    students = [
        {"name": "Alice", "score": 92},
        {"name": "Bob",   "score": 74},
        {"name": "Carol", "score": 88},
        {"name": "Dave",  "score": 61},
        {"name": "Eve",   "score": 95},
    ]
    result = get_top_scorers(students)
    print(result)
    assert result == ["Alice", "Carol", "Eve"], f"Got {result}"

    pairs = [("a", 1), ("b", 0), ("c", ""), ("d", "hello"), ("e", None), ("f", [1])]
    result = truthy_dict(pairs)
    print(result)
    assert result == {"a": 1, "d": "hello", "f": [1]}, f"Got {result}"

    paths = ["photo.JPG", "doc.pdf", "image.png", "data.PDF", "readme.md"]
    result = unique_extensions(paths)
    print(result)
    assert result == {"jpg", "pdf", "png", "md"}, f"Got {result}"

    matrix = [[1, 2, 3], [4, 6, 8], [9, 10, 12]]
    result = flat_divisible(matrix)
    print(result)
    assert result == [3, 6, 9, 12], f"Got {result}"

    print("✓ All tests passed!")
