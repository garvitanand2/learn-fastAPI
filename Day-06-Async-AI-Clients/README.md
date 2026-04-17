# Day 06: Async Programming And External AI Clients

## What You Will Learn

- How `async def` endpoints work in FastAPI
- Why non-blocking I/O matters for external AI API calls
- How to wrap an OpenAI-compatible API behind a service class
- How to run multiple completions concurrently with `asyncio.gather`
- How to degrade gracefully when an API key is missing

## Concepts

- `async def` and `await`
- `httpx.AsyncClient` for non-blocking HTTP calls
- Timeouts and graceful fallback to mock completions
- Batch processing with `asyncio.gather`
- Dependency injection for the provider client

## Why This Matters In GenAI

LLM and embedding calls are network-bound. If your API blocks on each call, throughput collapses quickly. Async lets your service handle more concurrent requests, which is essential for AI products that call external providers or internal model gateways.

## Code Walkthrough

### `ai_client.py` — `LLMProviderClient`

```python
class LLMProviderClient:
    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.default_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
```

All configuration is read from environment variables so the same code works locally (with a mock) and in production (with a real key).

```python
    async def complete(self, prompt: str, model: str | None = None) -> dict[str, str]:
        chosen_model = model or self.default_model

        if not self.api_key:
            return self._mock_completion(prompt=prompt, model=chosen_model)

        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(...)
```

Two key details:
1. If `OPENAI_API_KEY` is absent, the method returns a mock response immediately — the example is fully runnable without credentials.
2. `httpx.AsyncClient` is used inside an `async with` block so the connection is properly closed after each call.

The `except httpx.HTTPError` block also falls back to a mock if the real API call fails — useful during learning and network outages.

### `app.py` — Routes

```python
def get_llm_client() -> LLMProviderClient:
    return LLMProviderClient()
```

`get_llm_client` is a dependency factory. FastAPI calls it for each request. In production you would use `lru_cache` or a lifespan-scoped singleton instead.

---

## API Endpoints

### `POST /llm/complete`

**What it does:** Sends a single prompt to the LLM client and returns the completion. If `model` is omitted, the client's default model (`gpt-4o-mini`) is used.

**Request body:**
```json
{
  "prompt": "What is Retrieval-Augmented Generation?",
  "model": "gpt-4o-mini"
}
```

**Response (real API key set):**
```json
{
  "model": "gpt-4o-mini",
  "output": "RAG is a technique that combines..."
}
```

**Response (no API key — mock mode):**
```json
{
  "model": "gpt-4o-mini",
  "output": "Mock completion for prompt: What is Retrieval-Augmented Generation?"
}
```

---

### `POST /llm/batch`

**What it does:** Accepts a list of 1–5 prompts and fires them all concurrently using `asyncio.gather`. All tasks run in parallel — the total wall-clock time is roughly the latency of the slowest single call, not the sum.

**Request body:**
```json
{
  "prompts": [
    "Explain embeddings in one sentence.",
    "What is a vector database?",
    "Why is FastAPI good for AI APIs?"
  ],
  "model": null
}
```

**Response:**
```json
{
  "count": 3,
  "results": [
    {"model": "gpt-4o-mini", "output": "..."},
    {"model": "gpt-4o-mini", "output": "..."},
    {"model": "gpt-4o-mini", "output": "..."}
  ]
}
```

---

## Files

- `ai_client.py` — async HTTP client wrapping the OpenAI-compatible API
- `app.py` — FastAPI routes for single and batch completion

## Run It

```bash
cd Day-06-Async-AI-Clients
uvicorn app:app --reload
```

Set `OPENAI_API_KEY` to hit the real API, or leave it unset to use mock responses.

## Bonus

Measure the response time for one prompt via `/llm/complete` versus three prompts via `/llm/batch`. The batch should be only marginally slower than the single call — that is the value of `asyncio.gather`.
