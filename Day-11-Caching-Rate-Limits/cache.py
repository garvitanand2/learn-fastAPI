import os
import time

try:
    import redis.asyncio as redis
except ImportError:  # pragma: no cover - optional dependency path
    redis = None


class InMemoryCache:
    def __init__(self) -> None:
        self.store: dict[str, tuple[float, object]] = {}
        self.serialized = False

    async def get(self, key: str) -> object | None:
        item = self.store.get(key)
        if not item:
            return None

        expires_at, value = item
        if time.time() > expires_at:
            del self.store[key]
            return None
        return value

    async def set(self, key: str, value: object, ttl_seconds: int) -> None:
        self.store[key] = (time.time() + ttl_seconds, value)


class RedisCache:
    def __init__(self, redis_url: str) -> None:
        self.client = redis.from_url(redis_url, decode_responses=True)
        self.serialized = True

    async def get(self, key: str) -> str | None:
        return await self.client.get(key)

    async def set(self, key: str, value: str, ttl_seconds: int) -> None:
        await self.client.set(key, value, ex=ttl_seconds)


def build_cache() -> InMemoryCache | RedisCache:
    redis_url = os.getenv("REDIS_URL")
    if redis and redis_url:
        return RedisCache(redis_url=redis_url)
    return InMemoryCache()
