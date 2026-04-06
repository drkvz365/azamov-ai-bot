# ============================================================
#  A'zamov AI Bot — AI Client (Groq via OpenAI-compatible API)
# ============================================================

import asyncio
import hashlib
import logging
import time
from collections import OrderedDict
from typing import Optional

import httpx

from config import (GROQ_API_KEY, GROQ_BASE_URL, GROQ_MODEL,
                    SYSTEM_PROMPT, CACHE_TTL, CACHE_MAX_SIZE,
                    MAX_HISTORY_MESSAGES)

logger = logging.getLogger(__name__)


# ── Simple LRU + TTL Cache ────────────────────────────────────
class ResponseCache:
    def __init__(self, max_size: int = CACHE_MAX_SIZE, ttl: int = CACHE_TTL):
        self._store: OrderedDict[str, tuple[str, float]] = OrderedDict()
        self._max = max_size
        self._ttl = ttl

    def _key(self, messages: list[dict]) -> str:
        raw = str([(m["role"], m["content"]) for m in messages])
        return hashlib.md5(raw.encode()).hexdigest()

    def get(self, messages: list[dict]) -> Optional[str]:
        k = self._key(messages)
        if k in self._store:
            val, ts = self._store[k]
            if time.time() - ts < self._ttl:
                self._store.move_to_end(k)
                return val
            del self._store[k]
        return None

    def set(self, messages: list[dict], response: str):
        k = self._key(messages)
        if len(self._store) >= self._max:
            self._store.popitem(last=False)
        self._store[k] = (response, time.time())

    def clear(self):
        self._store.clear()


cache = ResponseCache()


# ── AI Client ─────────────────────────────────────────────────
class AIClient:
    def __init__(self):
        self._client = httpx.AsyncClient(
            base_url=GROQ_BASE_URL,
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json",
            },
            timeout=60.0,
        )

    async def chat(self, history: list[dict], user_message: str) -> str:
        """
        Build messages list, check cache, call Groq, return text.
        history = list of {role, content} dicts (prior turns)
        """
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]

        # Trim history to max window
        trimmed = history[-MAX_HISTORY_MESSAGES:]
        messages.extend(trimmed)
        messages.append({"role": "user", "content": user_message})

        # Cache check (only for pure single-turn or last 2 turns)
        cache_key_msgs = messages[-3:]  # system + last user for cache key
        cached = cache.get(cache_key_msgs)
        if cached:
            logger.debug("Cache hit")
            return cached

        try:
            response = await self._client.post(
                "/chat/completions",
                json={
                    "model": GROQ_MODEL,
                    "messages": messages,
                    "max_tokens": 1024,
                    "temperature": 0.7,
                    "top_p": 0.9,
                },
            )
            response.raise_for_status()
            data = response.json()
            text = data["choices"][0]["message"]["content"].strip()
            cache.set(cache_key_msgs, text)
            return text

        except httpx.HTTPStatusError as e:
            logger.error(f"AI HTTP error {e.response.status_code}: {e.response.text}")
            return "Kechirasiz, hozir texnik nosozlik yuz berdi. Iltimos, biroz kutib qayta urinib ko'ring. 🙏"
        except Exception as e:
            logger.error(f"AI client error: {e}")
            return "Kechirasiz, javob olishda xatolik yuz berdi. Iltimos, qayta urinib ko'ring."

    async def close(self):
        await self._client.aclose()


ai_client = AIClient()
