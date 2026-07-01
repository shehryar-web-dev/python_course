# ============================================================
# EXERCISE 2 — Parametrized tests for is_valid_email()
# ============================================================
# Write the function `is_valid_email(email: str) -> bool`
# AND write parametrized pytest tests covering at least 12 cases.
#
# Rules for a valid email (simplified):
#   - Must have exactly one @
#   - Local part (before @): at least 1 character, letters/digits/._-
#   - Domain (after @): at least one dot, no leading/trailing dots or hyphens
#   - Total length: 3 to 254 characters
#
# Run: uv run pytest exercise_02.py -v
# ============================================================
import re
import pytest


def is_valid_email(email: str) -> bool:
    """Return True if email looks valid, False otherwise."""
    # YOUR CODE HERE
    # Hint: a simple regex is fine for this exercise
    pass


# ── Tests ─────────────────────────────────────────────────────
# Write at least 12 parametrized test cases.
# Include a mix of valid AND invalid emails.
# Think about edge cases: empty string, missing @, multiple @,
# no domain, no TLD, spaces, too long, etc.

@pytest.mark.parametrize("email, expected", [
    # ── VALID ─────────────────────────────────────────────────
    ("user@example.com",          True),
    ("user.name+tag@sub.domain.org", True),
    # ADD MORE VALID CASES HERE...

    # ── INVALID ───────────────────────────────────────────────
    ("",                          False),
    ("notanemail",                False),
    ("@missinglocal.com",        False),
    # ADD MORE INVALID CASES HERE...
    # Think: double @, spaces, no TLD, trailing dot, etc.
])
def test_is_valid_email(email, expected):
    result = is_valid_email(email)
    assert result == expected, f"is_valid_email({email!r}) returned {result}, expected {expected}"


# ── Boundary case: very long email ───────────────────────────
def test_email_max_length():
    long_local = "a" * 64
    long_domain = "b" * 185 + ".com"    # total 64 + 1 + 189 = 254 chars
    valid_long = f"{long_local}@{long_domain}"
    assert len(valid_long) == 254
    assert is_valid_email(valid_long) is True

def test_email_too_long():
    long_local = "a" * 65
    long_domain = "b" * 185 + ".com"    # total 65 + 1 + 189 = 255 chars
    too_long = f"{long_local}@{long_domain}"
    assert is_valid_email(too_long) is False
