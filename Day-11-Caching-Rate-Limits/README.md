# Day 11: Caching And Rate Limiting

## What You Will Learn

- How to cache expensive responses
- Why rate limits protect both cost and stability
- How to build a simple in-memory limiter
- Where Redis fits into production AI systems

## Concepts

- TTL-based caching
- Request throttling
- Abuse prevention
- Cost control
- In-memory versus Redis-backed architecture

## Why This Matters In GenAI

AI APIs are often expensive and easy to abuse. Caching prevents repeated work for identical requests, and rate limiting protects your providers, your budget, and your latency under load.

## Run It

```bash
cd Day-11-Caching-Rate-Limits
uvicorn main:app --reload
```

## Endpoints To Try

- `GET /embeddings?text=fastapi`

Call the same text twice and observe the `source` field change from `generated` to `cache`.

## Bonus

Replace the in-memory cache with Redis and preserve the same API contract.

