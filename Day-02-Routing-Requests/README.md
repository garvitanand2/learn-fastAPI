# Day 02: Routing, Path Params, And Query Params

## What You Will Learn

- How to create multiple endpoints
- How to use path parameters
- How to use query parameters for filtering and pagination
- How to model routing patterns that show up in real AI APIs

## Concepts

- Path parameters with `Path()`
- Query parameters with `Query()` — including constraints, defaults, and types
- Enum-based route validation
- Simple filtering and pagination patterns
- In-memory data structures as lightweight fakes

## Why This Matters In GenAI

Real AI APIs often route by provider, model, team, or workspace. Query parameters are common for prompt search, dataset filtering, pagination, and retrieval configuration. Strong routing conventions make backend systems easier to evolve.

## Code Walkthrough (`app.py`)

### Provider Enum

```python
class Provider(str, Enum):
    openai = "openai"
    anthropic = "anthropic"
    google = "google"
```

`Provider` inherits from both `str` and `Enum` so FastAPI can validate the path segment against the allowed values and show them as options in `/docs`. Any unknown provider returns a 422 automatically.

### In-Memory Data

```python
MODEL_CATALOG = {
    "openai": ["gpt-4o-mini", "text-embedding-3-small", "gpt-4.1-mini"],
    "anthropic": ["claude-3-5-sonnet", "claude-3-haiku"],
    "google": ["gemini-1.5-flash", "gemini-1.5-pro"],
}

PROMPTS = {
    1: {"name": "rag-answer", "tag": "retrieval"},
    2: {"name": "support-bot", "tag": "customer-service"},
    3: {"name": "meeting-summary", "tag": "summarization"},
}
```

These plain dicts act as fake databases so you can focus on routing logic without setting up a real persistence layer.

---

## API Endpoints

### `GET /providers/{provider}/models`

**What it does:** Lists models available for a given AI provider. Accepts an optional `limit` (1–10, default 5) and a boolean `premium_only` flag that filters out smaller/cheaper models (those with "mini" or "haiku" in the name).

**Path parameter:** `provider` — must be one of `openai`, `anthropic`, `google`. FastAPI validates this via the `Provider` enum and returns 422 for unknown values.

**Query parameters:**
- `limit` — `int`, default `5`, constrained to `ge=1, le=10`
- `premium_only` — `bool`, default `False`. When `True`, strips models whose names contain `"mini"` or `"haiku"`

**Example request:**
```
GET /providers/openai/models?limit=2&premium_only=true
```

**Example response:**
```json
{
  "provider": "openai",
  "models": ["text-embedding-3-small"],
  "count": 1
}
```

---

### `GET /prompts/{prompt_id}`

**What it does:** Fetches a single prompt entry by its integer ID. Optionally includes a template string in the response.

**Path parameter:** `prompt_id` — `int`, validated with `gt=0`. Passing `0` or a negative number returns 422 without hitting any route logic.

**Query parameter:**
- `include_template` — `bool`, default `False`. When `True`, adds a `"template"` key to the response

**Example request:**
```
GET /prompts/1?include_template=true
```

**Example response:**
```json
{
  "prompt_id": 1,
  "prompt": {"name": "rag-answer", "tag": "retrieval"},
  "template": "You are a helpful AI assistant. Use the provided context."
}
```

**If not found:**
```json
{ "error": "Prompt not found" }
```

---

### `GET /search`

**What it does:** Full-text search over prompt names with optional tag filtering and pagination. Demonstrates how you would build a simple retrieval endpoint over a prompt library.

**Query parameters:**
- `q` — `str`, required, minimum 2 characters. Matches against prompt `name` (case-insensitive substring match)
- `tag` — `str`, optional. Exact match against prompt `tag`
- `skip` — `int`, default `0`, `ge=0`. Pagination offset
- `limit` — `int`, default `10`, constrained to `ge=1, le=25`. Page size

**Example request:**
```
GET /search?q=rag&tag=retrieval
```

**Example response:**
```json
{
  "query": "rag",
  "results": [{"prompt_id": 1, "name": "rag-answer", "tag": "retrieval"}],
  "total": 1
}
```

---

## Run It

```bash
cd Day-02-Routing-Requests
uvicorn app:app --reload
```

## Bonus

Add a new provider enum value such as `mistral` or `groq` and update `MODEL_CATALOG` with a few fake model names. Watch how the `/docs` schema updates automatically.
