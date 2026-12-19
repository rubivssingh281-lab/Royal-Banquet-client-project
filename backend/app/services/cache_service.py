from __future__ import annotations

import time
from typing import Any, Dict, Optional, Tuple


class TTLCache:
    """Bounded in-memory TTL cache for read-heavy public endpoints."""

    def __init__(self, ttl_seconds: int = 300, max_entries: int = 256):
        self.ttl_seconds = ttl_seconds
        self.max_entries = max_entries
        self._store: Dict[str, Tuple[float, Any]] = {}

    def get(self, key: str) -> Optional[Any]:
        entry = self._store.get(key)
        if entry is None:
            return None
        expires_at, value = entry
        if time.monotonic() >= expires_at:
            del self._store[key]
            return None
        return value

    def set(self, key: str, value: Any) -> None:
        now = time.monotonic()
        if len(self._store) >= self.max_entries:
            expired = [k for k, (exp, _) in self._store.items() if exp <= now]
            for k in expired:
                del self._store[k]
            while len(self._store) >= self.max_entries:
                oldest = next(iter(self._store))
                del self._store[oldest]
        self._store[key] = (now + self.ttl_seconds, value)

    def invalidate(self, key: Optional[str] = None) -> None:
        if key is None:
            self._store.clear()
        else:
            self._store.pop(key, None)


public_read_cache = TTLCache(ttl_seconds=300, max_entries=128)
