# ============================================================
#  A'zamov AI Bot — Rate Limiter (per-user sliding window)
# ============================================================

import time
import asyncio
from collections import defaultdict, deque
from config import RATE_LIMIT_MESSAGES, RATE_LIMIT_WINDOW, RATE_LIMIT_COOLDOWN


class RateLimiter:
    def __init__(self):
        # user_id -> deque of timestamps
        self._windows: dict[int, deque] = defaultdict(deque)
        # user_id -> cooldown_until timestamp
        self._cooldowns: dict[int, float] = {}

    def is_allowed(self, user_id: int) -> tuple[bool, int]:
        """
        Returns (allowed, seconds_to_wait).
        seconds_to_wait = 0 when allowed.
        """
        now = time.time()

        # Check active cooldown
        if user_id in self._cooldowns:
            until = self._cooldowns[user_id]
            if now < until:
                return False, int(until - now)
            else:
                del self._cooldowns[user_id]

        window = self._windows[user_id]

        # Purge expired timestamps
        while window and now - window[0] > RATE_LIMIT_WINDOW:
            window.popleft()

        if len(window) >= RATE_LIMIT_MESSAGES:
            # Impose cooldown
            self._cooldowns[user_id] = now + RATE_LIMIT_COOLDOWN
            return False, RATE_LIMIT_COOLDOWN

        window.append(now)
        return True, 0

    def reset(self, user_id: int):
        self._windows[user_id].clear()
        self._cooldowns.pop(user_id, None)


rate_limiter = RateLimiter()
