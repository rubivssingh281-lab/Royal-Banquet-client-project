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

    def __init__(self, requests_limit: int, window_seconds: int = 60, max_tracked_ips: int = 10000):
        self.requests_limit = requests_limit
        self.window_seconds = window_seconds
        self.max_tracked_ips = max_tracked_ips
        # client_ip -> list of timestamps
        self._history: Dict[str, List[float]] = defaultdict(list)

    def _get_client_ip(self, request: Request) -> str:
        if request.client and request.client.host:
            return request.client.host
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            return forwarded.split(",")[0].strip()[:64]
        return "127.0.0.1"

    def _prune_stale_keys(self, window_start: float) -> None:
        if len(self._history) <= self.max_tracked_ips:
            return
        stale = [ip for ip, times in self._history.items() if not times or times[-1] <= window_start]
        for ip in stale:
            del self._history[ip]
        # Bound memory strictly if still over cap
        while len(self._history) > self.max_tracked_ips:
            oldest_key = next(iter(self._history))
            del self._history[oldest_key]

    async def __call__(self, request: Request) -> None:
        client_ip = self._get_client_ip(request)
        now = time.monotonic()
        window_start = now - self.window_seconds
        self._prune_stale_keys(window_start)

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
testimonial_rate_limiter = InMemoryRateLimiter(requests_limit=5, window_seconds=60)
