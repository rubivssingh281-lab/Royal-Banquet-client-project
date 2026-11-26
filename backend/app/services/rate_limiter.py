from __future__ import annotations

import time
from collections import defaultdict
from typing import Dict, List
from fastapi import HTTPException, Request, status


class InMemoryRateLimiter:
    """
    Sliding-window in-memory rate limiter designed for endpoint defense against
    brute-force credential guessing, enumeration, and API denial-of-service.
    """

    def __init__(self, requests_limit: int, window_seconds: int = 60):
        self.requests_limit = requests_limit
        self.window_seconds = window_seconds
        # client_ip -> list of timestamps
        self._history: Dict[str, List[float]] = defaultdict(list)

    def _get_client_ip(self, request: Request) -> str:
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            return forwarded.split(",")[0].strip()
        real_ip = request.headers.get("x-real-ip")
        if real_ip:
            return real_ip.strip()
        return request.client.host if request.client else "127.0.0.1"

    async def __call__(self, request: Request) -> None:
        client_ip = self._get_client_ip(request)
        now = time.monotonic()
        window_start = now - self.window_seconds

        # Prune old timestamps
        timestamps = [ts for ts in self._history[client_ip] if ts > window_start]
        self._history[client_ip] = timestamps

        if len(timestamps) >= self.requests_limit:
            retry_after = int(self.window_seconds - (now - timestamps[0]))
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded. Maximum {self.requests_limit} requests per {self.window_seconds}s. Try again in {max(1, retry_after)} seconds.",
                headers={"Retry-After": str(max(1, retry_after))}
            )

        self._history[client_ip].append(now)


# Pre-configured singletons for high-risk endpoints
auth_rate_limiter = InMemoryRateLimiter(requests_limit=5, window_seconds=60)
inquiry_rate_limiter = InMemoryRateLimiter(requests_limit=15, window_seconds=60)
