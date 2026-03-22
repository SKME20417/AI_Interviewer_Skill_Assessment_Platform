import json
from typing import Any, Optional

import redis.asyncio as aioredis
from redis.asyncio import Redis

from app.core.config import settings
from app.core.logging_config import get_logger

logger = get_logger(__name__)

_redis_client: Optional[Redis] = None


async def get_redis() -> Redis:
    """Return the shared Redis client, initialising it on first call."""
    global _redis_client
    if _redis_client is None:
        _redis_client = aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
            max_connections=50,
            socket_connect_timeout=5,
            socket_timeout=5,
            retry_on_timeout=True,
        )
    return _redis_client


async def close_redis() -> None:
    global _redis_client
    if _redis_client:
        await _redis_client.aclose()
        _redis_client = None


class RedisSessionStore:
    """High-level session state store for interview sessions."""

    PREFIX = "session:"
    PROCTORING_PREFIX = "proctoring:"
    LOCK_PREFIX = "lock:"

    def __init__(self, client: Redis) -> None:
        self._client = client

    async def set_session(
        self, session_id: str, data: dict[str, Any], ttl: int = settings.redis_session_ttl
    ) -> None:
        key = f"{self.PREFIX}{session_id}"
        await self._client.setex(key, ttl, json.dumps(data))
        logger.debug("session_state_written", session_id=session_id, key=key)

    async def get_session(self, session_id: str) -> Optional[dict[str, Any]]:
        key = f"{self.PREFIX}{session_id}"
        raw = await self._client.get(key)
        if raw is None:
            return None
        return json.loads(raw)

    async def update_session(self, session_id: str, updates: dict[str, Any]) -> None:
        data = await self.get_session(session_id)
        if data is None:
            data = {}
        data.update(updates)
        await self.set_session(session_id, data)

    async def delete_session(self, session_id: str) -> None:
        await self._client.delete(f"{self.PREFIX}{session_id}")

    async def append_proctoring_flag(self, session_id: str, flag: dict[str, Any]) -> None:
        key = f"{self.PROCTORING_PREFIX}{session_id}"
        await self._client.rpush(key, json.dumps(flag))
        await self._client.expire(key, settings.redis_session_ttl)

    async def get_proctoring_flags(self, session_id: str) -> list[dict[str, Any]]:
        key = f"{self.PROCTORING_PREFIX}{session_id}"
        items = await self._client.lrange(key, 0, -1)
        return [json.loads(item) for item in items]

    async def acquire_lock(self, resource: str, ttl: int = 30) -> bool:
        """Distributed lock using Redis SET NX. Returns True if acquired."""
        key = f"{self.LOCK_PREFIX}{resource}"
        result = await self._client.set(key, "1", nx=True, ex=ttl)
        return result is True

    async def release_lock(self, resource: str) -> None:
        await self._client.delete(f"{self.LOCK_PREFIX}{resource}")

    async def cache_set(self, key: str, value: Any, ttl: int = 300) -> None:
        await self._client.setex(key, ttl, json.dumps(value))

    async def cache_get(self, key: str) -> Optional[Any]:
        raw = await self._client.get(key)
        return json.loads(raw) if raw else None

    async def cache_delete(self, key: str) -> None:
        await self._client.delete(key)
