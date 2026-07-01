# ============================================================
# PHASE 2 PROJECT — URL Shortener Library
# ============================================================
# A pure Python package (no web framework yet).
# Demonstrates: OOP, decorators, type hints, custom exceptions,
#               generators, dataclasses, context managers.
#
# Usage:
#   from url_shortener.shortener import URLShortener
#   shortener = URLShortener(base_url="https://short.ly")
#   code = shortener.shorten("https://example.com/very/long/path")
#   url  = shortener.resolve(code)
# ============================================================
import hashlib
import time
import functools
from dataclasses import dataclass, field


# ── Custom Exceptions ─────────────────────────────────────────
class URLShortenerError(Exception):
    """Base exception for URL shortener."""

class URLNotFoundError(URLShortenerError):
    """Raised when a short code doesn't exist."""
    def __init__(self, code: str):
        super().__init__(f"Short code '{code}' not found")

class URLExpiredError(URLShortenerError):
    """Raised when a short code has expired."""
    def __init__(self, code: str):
        super().__init__(f"Short code '{code}' has expired")

class InvalidURLError(URLShortenerError):
    """Raised when the URL is invalid."""
    def __init__(self, url: str):
        super().__init__(f"Invalid URL: '{url}'")


# ── Data Model ───────────────────────────────────────────────
@dataclass
class ShortLink:
    code: str
    original_url: str
    created_at: float = field(default_factory=time.time)
    expires_at: float | None = None    # None = never expires
    click_count: int = 0

    @property
    def is_expired(self) -> bool:
        if self.expires_at is None:
            return False
        return time.time() > self.expires_at

    @property
    def age_seconds(self) -> float:
        return time.time() - self.created_at


# ── Decorator: log method calls ──────────────────────────────
def _log_call(func):
    @functools.wraps(func)
    def wrapper(self, *args, **kwargs):
        if self._logging:
            print(f"[URLShortener] {func.__name__}({', '.join(map(repr, args))})")
        return func(self, *args, **kwargs)
    return wrapper


# ── Main Class ───────────────────────────────────────────────
class URLShortener:
    def __init__(self, base_url: str = "https://short.ly", logging: bool = False):
        self.base_url = base_url.rstrip("/")
        self._store: dict[str, ShortLink] = {}
        self._logging = logging

    def _generate_code(self, url: str, length: int = 6) -> str:
        """Generate a short code from a URL using SHA-256."""
        hash_bytes = hashlib.sha256(url.encode()).hexdigest()
        return hash_bytes[:length]

    def _validate_url(self, url: str) -> None:
        """Validate the URL format."""
        if not url.startswith(("http://", "https://")):
            raise InvalidURLError(url)
        if len(url) < 10:
            raise InvalidURLError(url)

    @_log_call
    def shorten(self, url: str, ttl_seconds: float | None = None) -> str:
        """Shorten a URL. Returns the short code.

        Args:
            url: The original URL to shorten.
            ttl_seconds: Time-to-live in seconds. None = never expires.

        Returns:
            The short code (not the full URL).
        """
        self._validate_url(url)

        # Check if already shortened
        for link in self._store.values():
            if link.original_url == url:
                return link.code

        code = self._generate_code(url)

        # Handle collisions — append counter
        base_code = code
        counter = 1
        while code in self._store:
            code = f"{base_code}{counter}"
            counter += 1

        expires_at = time.time() + ttl_seconds if ttl_seconds else None
        self._store[code] = ShortLink(
            code=code,
            original_url=url,
            expires_at=expires_at,
        )
        return code

    def short_url(self, url: str, **kwargs) -> str:
        """Shorten and return the FULL short URL."""
        code = self.shorten(url, **kwargs)
        return f"{self.base_url}/{code}"

    @_log_call
    def resolve(self, code: str) -> str:
        """Resolve a short code to the original URL.

        Raises:
            URLNotFoundError: If the code doesn't exist.
            URLExpiredError: If the link has expired.
        """
        if code not in self._store:
            raise URLNotFoundError(code)

        link = self._store[code]

        if link.is_expired:
            del self._store[code]   # clean up expired link
            raise URLExpiredError(code)

        link.click_count += 1
        return link.original_url

    @_log_call
    def delete(self, code: str) -> bool:
        """Delete a short link. Returns True if deleted, False if not found."""
        if code in self._store:
            del self._store[code]
            return True
        return False

    def get_stats(self, code: str) -> dict:
        """Get stats for a short link."""
        if code not in self._store:
            raise URLNotFoundError(code)
        link = self._store[code]
        return {
            "code": link.code,
            "url": link.original_url,
            "clicks": link.click_count,
            "age_seconds": round(link.age_seconds, 2),
            "expires_at": link.expires_at,
            "expired": link.is_expired,
        }

    def active_links(self) -> list[ShortLink]:
        """Return all non-expired links."""
        return [link for link in self._store.values() if not link.is_expired]

    def all_links(self):
        """Generator that yields all ShortLink objects."""
        yield from self._store.values()

    def top_links(self, n: int = 10) -> list[ShortLink]:
        """Return top n links by click count."""
        return sorted(self._store.values(), key=lambda l: l.click_count, reverse=True)[:n]

    def cleanup_expired(self) -> int:
        """Remove all expired links. Returns count of removed links."""
        expired = [code for code, link in self._store.items() if link.is_expired]
        for code in expired:
            del self._store[code]
        return len(expired)

    def __len__(self) -> int:
        return len(self._store)

    def __contains__(self, code: str) -> bool:
        return code in self._store

    def __repr__(self) -> str:
        return f"URLShortener(base_url={self.base_url!r}, links={len(self)})"
