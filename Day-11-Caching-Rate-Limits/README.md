# Day 11: Caching And Rate Limiting

## What You Will Learn

- How to cache expensive responses with TTL
- Why rate limits protect both cost and stability
- How to build a simple in-memory rate limiter
- Where Redis fits into production AI systems

## Concepts

- TTL-based (time-to-live) caching
- Cache-aside pattern (check cache, generate if missing)
- Request throttling with sliding-window tracking
- Abuse prevention and cost control
- In-memory versus Redis-backed architecture

## Why This Matters In GenAI

AI APIs are often expensive and easy to abuse. Caching prevents repeated work for identical requests, and rate limiting protects your providers, your budget, and your latency under load.

## Code Walkthrough

### `cache.py` — Caching Backends

```python
class InMemoryCache:
    def __init__(self) -> None:
        self.store: dict[str, tuple[float, object]] = {}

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
```

Simple in-memory cache with TTL support. Each cached entry is a tuple of (expiration_time, value). When you `get()`, it checks if the entry has expired and deletes it if so.

```python
class RedisCache:
    def __init__(self, redis_url: str) -> None:
        self.client = redis.from_url(redis_url, decode_responses=True)

    async def get(self, key: str) -> str | None:
        return await self.client.get(key)

    async def set(self, key: str, value: str, ttl_seconds: int) -> None:
        await self.client.set(key, value, ex=ttl_seconds)
```

Redis cache for production. If `REDIS_URL` is set, the app uses Redis; otherwise, it falls back to InMemoryCache.

### `rate_limit.py` — Rate Limiting

```python
class SimpleRateLimiter:
    def __init__(self, max_requests: int, window_seconds: int) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.history: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str) -> tuple[bool, int]:
        now = time.time()
        timestamps = self.history[key]

        # Remove old timestamps outside the window
        while timestamps and now - timestamps[0] > self.window_seconds:
            timestamps.popleft()

        if len(timestamps) >= self.max_requests:
            retry_after = int(self.window_seconds - (now - timestamps[0]))
            return False, max(retry_after, 1)

        timestamps.append(now)
        return True, 0
```

Sliding-window rate limiter. It tracks request timestamps for each client (keyed by IP). When a request comes in:
1. Remove timestamps older than the window
2. If the count >= `max_requests`, deny the request and return how long to wait
3. Otherwise, allow it and record the timestamp

### `main.py` — Cache and Rate Limiting

```python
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
```

The cache-aside pattern:
1. Check if the embedding is in cache
2. If found, return it with `source: "cache"`
3. If not, generate it, store in cache with 120-second TTL, and return with `source: "generated"`

---

## API Endpoints

### `GET /embeddings`

**What it does:** Creates or retrieves an embedding for the given text. Uses caching to avoid regenerating embeddings for the same input. Rate-limited to 5 requests per 60 seconds per client IP.

**Query parameters:**
- `text` — the text to embed

**Example requests:**

First call (cache miss):
```bash
curl "http://localhost:8000/embeddings?text=fastapi"
```

**Response:**
```json
{
  "source": "generated",
  "embedding": [0.2445, 0.5678, ...]
}
```

Second call within 2 minutes (cache hit):
```bash
curl "http://localhost:8000/embeddings?text=fastapi"
```

**Response:**
```json
{
  "source": "cache",
  "embedding": [0.2445, 0.5678, ...]
}
```

**After 5 requests in 60 seconds (rate limit exceeded):**
```json
{
  "detail": "Rate limit exceeded. Retry in 42 seconds."
}
```

Status: 429 Too Many Requests

---

## Run It

```bash
cd Day-11-Caching-Rate-Limits
uvicorn main:app --reload
```

## Testing

1. **Call with same text twice:**
   ```bash
   curl "http://localhost:8000/embeddings?text=vector+database"
   # Response: {"source": "generated", ...}

   curl "http://localhost:8000/embeddings?text=vector+database"
   # Response: {"source": "cache", ...}
   ```

2. **Exceed rate limit:**
   ```bash
   for i in {1..6}; do
     curl "http://localhost:8000/embeddings?text=test"
   done
   # First 5 succeed; 6th returns 429
   ```

## Bonus

Replace the in-memory cache with Redis and preserve the same API contract.

## Production Note

For multi-instance deployments, use Redis for both caching and rate limiting. In-memory state does not sync across instances.
