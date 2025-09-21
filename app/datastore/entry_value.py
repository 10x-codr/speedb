from datetime import datetime, timezone

from app.utils import now_ms


class EntryValue:
    def __init__(self, value: any, expires_at: int = None):
        self._value = value
        self._type = str
        self._expires_at = expires_at

    def get_value(self) -> any:
        return self._value

    def get_expires_at(self) -> int:
        return self._expires_at

    def is_expired(self) -> bool:
        return self._expires_at is not None and self._expires_at < now_ms()
