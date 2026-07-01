# ============================================================
# EXERCISE 3 — CSV Parser (no libraries)
# ============================================================
# Write a function `parse_csv(text)` that:
#   1. Takes a CSV string (first line is the header)
#   2. Returns a list of dicts, one dict per row
#   3. Keys come from the header row
#   4. Values are stripped of whitespace
#   5. Skip empty lines
#
# Expected:
#   csv_text = """name, age, city
#   Alice, 30, Berlin
#   Bob, 25, Paris
#   """
#
#   parse_csv(csv_text) →
#   [
#     {"name": "Alice", "age": "30", "city": "Berlin"},
#     {"name": "Bob",   "age": "25", "city": "Paris"},
#   ]
#
# Bonus: Write a second function `to_csv(rows)` that converts
#        a list of dicts back into a CSV string.
# ============================================================


def parse_csv(text: str) -> list[dict]:
    # YOUR CODE HERE
    pass


def to_csv(rows: list[dict]) -> str:
    # BONUS: YOUR CODE HERE
    pass


# ── Manual Tests ─────────────────────────────────────────────
if __name__ == "__main__":
    csv_text = """name, age, city
Alice, 30, Berlin
Bob, 25, Paris

Charlie, 22, London
"""

    result = parse_csv(csv_text)
    print(result)
    assert len(result) == 3
    assert result[0] == {"name": "Alice", "age": "30", "city": "Berlin"}
    assert result[1] == {"name": "Bob", "age": "25", "city": "Paris"}
    assert result[2] == {"name": "Charlie", "age": "22", "city": "London"}

    # Bonus test
    back_to_csv = to_csv(result)
    print(back_to_csv)
    re_parsed = parse_csv(back_to_csv)
    assert re_parsed == result

    print("✓ All tests passed!")
