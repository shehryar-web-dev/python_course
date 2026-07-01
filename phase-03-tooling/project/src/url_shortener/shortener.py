"""Core URL shortener logic."""
import hashlib
import logging
import time

from .exceptions import InvalidURLError, URLExpiredError, URLNotFoundError
from .models import ShortLink

logger = logging.getLogger(__name__)


class URLShortener:
    """In-memory URL shortener with TTL and click tracking."""

    def __init__(self, base_url: str = "https://short.ly") -> None:
        self.base_url = base_url.rstrip("/")
        self._store: dict[str, ShortLink] = {}

    def _validate_url(self, url: str) -> None:
        if not url.startswith(("http://", "https://")):
            raise InvalidURLError(url)

    def _generate_code(self, url: str, length: int = 6) -> str:
        return hashlib.sha256(url.encode()).hexdigest()[:length]

    def shorten(self, url: str, ttl_seconds: float | None = None) -> str:
        """Shorten a URL and return its short code."""
        self._validate_url(url)

        # Return existing code if already shortened
        for link in self._store.values():
            if link.original_url == url and not link.is_expired:
                logger.debug("URL already shortened: %s → %s", url, link.code)
                return link.code

        code = self._generate_code(url)
        base_code, counter = code, 1
        while code in self._store:
            code = f"{base_code}{counter}"
            counter += 1

        expires_at = time.time() + ttl_seconds if ttl_seconds else None
        self._store[code] = ShortLink(code=code, original_url=url, expires_at=expires_at)
        logger.info("Shortened %s → %s", url, code)
        return code

    def short_url(self, url: str, **kwargs: float | None) -> str:
        """Shorten and return the full short URL."""
        return f"{self.base_url}/{self.shorten(url, **kwargs)}"

    def resolve(self, code: str) -> str:
        """Resolve a short code to the original URL."""
        if code not in self._store:
            raise URLNotFoundError(code)

        link = self._store[code]
        if link.is_expired:
            del self._store[code]
            raise URLExpiredError(code)

        link.click_count += 1
        logger.debug("Resolved %s → %s (clicks: %d)", code, link.original_url, link.click_count)
        return link.original_url

    def delete(self, code: str) -> bool:
        """Delete a link. Returns True if deleted."""
        if code in self._store:
            del self._store[code]
            logger.info("Deleted short code: %s", code)
            return True
        return False

    def get_stats(self, code: str) -> dict:
        """Return stats for a short code."""
        if code not in self._store:
            raise URLNotFoundError(code)
        return self._store[code].to_dict()

    def cleanup_expired(self) -> int:
        """Remove expired links. Returns count removed."""
        expired = [c for c, link in self._store.items() if link.is_expired]
        for code in expired:
            del self._store[code]
        if expired:
            logger.info("Cleaned up %d expired link(s)", len(expired))
        return len(expired)

    def __len__(self) -> int:
        return len(self._store)

    def __contains__(self, code: str) -> bool:
        return code in self._store

    def __repr__(self) -> str:
        return f"URLShortener(base_url={self.base_url!r}, links={len(self)})"
