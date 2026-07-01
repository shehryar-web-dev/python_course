"""Tests for URLShortener — demonstrates pytest best practices."""
import time
import pytest

from url_shortener import URLShortener, URLNotFoundError, URLExpiredError, InvalidURLError


# ── Basic shorten / resolve ──────────────────────────────────

def test_shorten_returns_code(shortener: URLShortener) -> None:
    code = shortener.shorten("https://python.org")
    assert isinstance(code, str)
    assert len(code) > 0

def test_shorten_same_url_returns_same_code(shortener: URLShortener) -> None:
    code1 = shortener.shorten("https://python.org")
    code2 = shortener.shorten("https://python.org")
    assert code1 == code2

def test_different_urls_get_different_codes(shortener: URLShortener) -> None:
    code1 = shortener.shorten("https://python.org")
    code2 = shortener.shorten("https://fastapi.tiangolo.com")
    assert code1 != code2

def test_resolve_returns_original_url(shortener: URLShortener) -> None:
    url = "https://python.org"
    code = shortener.shorten(url)
    assert shortener.resolve(code) == url

def test_resolve_unknown_code_raises(shortener: URLShortener) -> None:
    with pytest.raises(URLNotFoundError):
        shortener.resolve("xxxxxx")


# ── Click tracking ───────────────────────────────────────────

def test_resolve_increments_click_count(shortener: URLShortener) -> None:
    code = shortener.shorten("https://python.org")
    assert shortener.get_stats(code)["click_count"] == 0
    shortener.resolve(code)
    shortener.resolve(code)
    assert shortener.get_stats(code)["click_count"] == 2


# ── Validation ──────────────────────────────────────────────

@pytest.mark.parametrize("bad_url", [
    "not-a-url",
    "ftp://example.com",
    "//missing-scheme.com",
    "",
])
def test_invalid_url_raises(shortener: URLShortener, bad_url: str) -> None:
    with pytest.raises(InvalidURLError):
        shortener.shorten(bad_url)


# ── TTL / expiry ─────────────────────────────────────────────

def test_expired_link_raises_on_resolve(shortener: URLShortener) -> None:
    code = shortener.shorten("https://temp.example.com", ttl_seconds=0.05)
    time.sleep(0.1)
    with pytest.raises(URLExpiredError):
        shortener.resolve(code)

def test_expired_link_removed_after_resolve_attempt(shortener: URLShortener) -> None:
    code = shortener.shorten("https://temp.example.com", ttl_seconds=0.05)
    time.sleep(0.1)
    with pytest.raises(URLExpiredError):
        shortener.resolve(code)
    assert code not in shortener


# ── Deletion ─────────────────────────────────────────────────

def test_delete_existing_returns_true(seeded_shortener: URLShortener) -> None:
    code = seeded_shortener.shorten("https://python.org")
    assert seeded_shortener.delete(code) is True
    assert code not in seeded_shortener

def test_delete_nonexistent_returns_false(shortener: URLShortener) -> None:
    assert shortener.delete("xxxxxx") is False


# ── Cleanup ──────────────────────────────────────────────────

def test_cleanup_removes_expired(shortener: URLShortener) -> None:
    shortener.shorten("https://expires.example.com", ttl_seconds=0.05)
    shortener.shorten("https://permanent.example.com")
    time.sleep(0.1)
    removed = shortener.cleanup_expired()
    assert removed == 1
    assert len(shortener) == 1


# ── Dunder methods ───────────────────────────────────────────

def test_len(seeded_shortener: URLShortener) -> None:
    assert len(seeded_shortener) == 3

def test_contains(seeded_shortener: URLShortener) -> None:
    code = seeded_shortener.shorten("https://python.org")
    assert code in seeded_shortener
    assert "xxxxxx" not in seeded_shortener
