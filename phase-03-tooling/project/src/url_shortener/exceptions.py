"""Custom exceptions for the URL shortener package."""


class URLShortenerError(Exception):
    """Base exception for the URL shortener."""


class URLNotFoundError(URLShortenerError):
    """Raised when a short code doesn't exist."""

    def __init__(self, code: str) -> None:
        super().__init__(f"Short code '{code}' not found")
        self.code = code


class URLExpiredError(URLShortenerError):
    """Raised when a short code has expired."""

    def __init__(self, code: str) -> None:
        super().__init__(f"Short code '{code}' has expired")
        self.code = code


class InvalidURLError(URLShortenerError):
    """Raised when the provided URL is not valid."""

    def __init__(self, url: str) -> None:
        super().__init__(f"Invalid URL: '{url}'")
        self.url = url
