# ============================================================
# EXERCISE 2 — Word Frequency Counter
# ============================================================
# Write a function `word_frequency(text)` that:
#   1. Converts text to lowercase
#   2. Removes punctuation (.,!?;:"'-)
#   3. Counts occurrences of each word
#   4. Returns a list of (word, count) tuples sorted by count
#      DESCENDING, then alphabetically for ties
#
# Expected output:
#   word_frequency("the cat sat on the mat the cat")
#   → [("the", 3), ("cat", 2), ("mat", 1), ("on", 1), ("sat", 1)]
#
# Hint: Use str.split(), str.lower(), str.replace() or str.translate()
#       Use sorted() with a key= argument
# ============================================================


def word_frequency(text: str) -> list:
    # YOUR CODE HERE
    pass


# ── Manual Tests ─────────────────────────────────────────────
if __name__ == "__main__":
    result = word_frequency("the cat sat on the mat the cat")
    print(result)
    assert result == [("the", 3), ("cat", 2), ("mat", 1), ("on", 1), ("sat", 1)]

    result2 = word_frequency("Hello, world! Hello, Python.")
    print(result2)
    assert result2 == [("hello", 2), ("python", 1), ("world", 1)]

    result3 = word_frequency("")
    print(result3)
    assert result3 == []

    print("✓ All tests passed!")
