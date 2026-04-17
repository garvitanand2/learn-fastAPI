import hashlib
import json

from fastapi import Depends, FastAPI, HTTPException, Request

from cache import build_cache
from rate_limit import SimpleRateLimiter


app = FastAPI(title="Day 11 - Caching and Rate Limits")

cache_backend = build_cache()
rate_limiter = SimpleRateLimiter(max_requests=5, window_seconds=60)


def make_embedding(text: str) -> list[float]:
    digest = hashlib.sha256(text.encode()).digest()[:12]
    return [round(byte / 255, 4) for byte in digest]


async def enforce_rate_limit(request: Request) -> None:
    key = request.client.host if request.client else "unknown"
    allowed, retry_after = rate_limiter.allow(key)
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. Retry in {retry_after} seconds.",
        )


@app.get("/embeddings")
async def create_embedding(text: str, _: None = Depends(enforce_rate_limit)) -> dict[str, object]:
    cache_key = f"embedding:{text.lower()}"
    cached_value = await cache_backend.get(cache_key)

    if cached_value:
        embedding = json.loads(cached_value) if isinstance(cached_value, str) else cached_value
        return {"source": "cache", "embedding": embedding}

    embedding = make_embedding(text)
    serialized = json.dumps(embedding) if getattr(cache_backend, "serialized", False) else embedding
    await cache_backend.set(cache_key, serialized, ttl_seconds=120)
    return {"source": "generated", "embedding": embedding}
