"""Data models for URL shortener."""
import time
from dataclasses import dataclass, field


@dataclass
class ShortLink:
    code: str
    original_url: str
    created_at: float = field(default_factory=time.time)
    expires_at: float | None = None
    click_count: int = 0

    @property
    def is_expired(self) -> bool:
        if self.expires_at is None:
            return False
        return time.time() > self.expires_at

    @property
    def age_seconds(self) -> float:
        return time.time() - self.created_at

    def to_dict(self) -> dict:
        return {
            "code": self.code,
            "original_url": self.original_url,
            "click_count": self.click_count,
            "age_seconds": round(self.age_seconds, 2),
            "expired": self.is_expired,
        }
