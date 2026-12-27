import math
import time

from limits import parse
from limits.storage import MemoryStorage
from limits.strategies import FixedWindowRateLimiter
from slowapi import Limiter
from slowapi.util import get_remote_address
from starlette.responses import JSONResponse


# Existing endpoint-specific limits.
limiter = Limiter(
    key_func=get_remote_address,
    headers_enabled=True
)


class GlobalRateLimitMiddleware:
    def __init__(self, app):
        self.app = app
        self.storage = MemoryStorage()
        self.rate_limiter = FixedWindowRateLimiter(self.storage)
        self.limit = parse("60/minute")

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        client = scope.get("client")
        ip_address = client[0] if client else "unknown"

        if not self.rate_limiter.hit(
            self.limit, "global", ip_address
        ):
            stats = self.rate_limiter.get_window_stats(
                self.limit, "global", ip_address
            )

            retry_after = max(
                1,
                math.ceil(stats.reset_time - time.time())
            )

            response = JSONResponse(
                status_code=429,
                content={"detail": "Global rate limit exceeded"},
                headers={"Retry-After": str(retry_after)}
            )

            await response(scope, receive, send)
            return

        await self.app(scope, receive, send)
