"""Shared pytest fixtures for url_shortener tests."""
import pytest

from url_shortener import URLShortener


@pytest.fixture
def shortener() -> URLShortener:
    """Provide a fresh URLShortener instance per test."""
    return URLShortener(base_url="https://short.ly")


@pytest.fixture
def seeded_shortener(shortener: URLShortener) -> URLShortener:
    """URLShortener pre-loaded with 3 links."""
    shortener.shorten("https://python.org")
    shortener.shorten("https://fastapi.tiangolo.com")
    shortener.shorten("https://docs.pydantic.dev")
    return shortener
