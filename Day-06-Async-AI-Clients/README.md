# Day 06: Async Programming And External AI Clients

## What You Will Learn

- How async endpoints work in FastAPI
- Why non-blocking I/O matters for external AI APIs
- How to use `httpx.AsyncClient`
- How to batch concurrent model calls with `asyncio.gather`

## Concepts

- `async def`
- Awaiting I/O
- Timeouts and graceful fallbacks
- Batch processing
- Wrapping an OpenAI-compatible API behind your own service

## Why This Matters In GenAI

LLM and embedding calls are network-bound. If your API blocks on each call, throughput collapses quickly. Async lets your service handle more concurrent requests, which is essential for AI products that call external providers or internal model gateways.

## Run It

```bash
cd Day-06-Async-AI-Clients
uvicorn app:app --reload
```

If `OPENAI_API_KEY` is not set, the example falls back to a mock response so you can still learn the flow offline.

## Endpoints To Try

- `POST /llm/complete`
- `POST /llm/batch`

## Bonus

Measure response time for one request versus a small batch. This is the beginning of thinking like an API performance engineer.

