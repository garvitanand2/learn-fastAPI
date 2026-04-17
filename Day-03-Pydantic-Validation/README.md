# Day 03: Pydantic And Validation

## What You Will Learn

- How to define request and response models with Pydantic
- How to apply field-level constraints (`min_length`, `ge`, `le`, etc.)
- How to write custom validators with `@field_validator`
- How to use `Literal` types to restrict allowed values
- Why data contracts are critical for AI APIs

## Concepts

- Pydantic `BaseModel` and `Field`
- `Literal` types for fixed-choice fields
- `@field_validator` for custom business logic
- Separate request and response models
- Automatic cost-tier inference from request parameters

## Why This Matters In GenAI

Prompt requests, generation settings, and embedding inputs all need strong validation. Without it, users can send malformed requests, cause costly failures, or trigger poor model behaviour. Pydantic helps your API reject bad inputs early with structured error messages.

## Code Walkthrough (`main.py`)

### `PromptRequest` — Request Model

```python
class PromptRequest(BaseModel):
    prompt: str = Field(..., min_length=10, max_length=500)
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)
    max_tokens: int = Field(default=200, ge=32, le=2048)
    task: Literal["summarize", "classify", "answer"]

    @field_validator("prompt")
    @classmethod
    def reject_placeholder_prompts(cls, value: str) -> str:
        if "lorem ipsum" in value.lower():
            raise ValueError("Replace placeholder text with a real prompt.")
        return value
```

- `prompt` must be 10–500 characters
- `temperature` must be 0.0–2.0 (typical LLM range)
- `max_tokens` must be 32–2048
- `task` is a closed set — any other string produces a 422
- The `@field_validator` on `prompt` adds a domain-specific rule: no lorem ipsum placeholder text

### `GenerationResponse` — Response Model

```python
class GenerationResponse(BaseModel):
    model: str
    task: str
    prompt_preview: str
    estimated_cost_tier: Literal["low", "medium", "high"]
```

Using a `response_model` means the client always gets the same shape. `prompt_preview` intentionally truncates the input to 80 chars — the full prompt is not echoed back.

### `EmbeddingConfig` — Embedding Configuration Model

```python
class EmbeddingConfig(BaseModel):
    provider: Literal["openai", "voyage", "local"]
    dimensions: int = Field(..., ge=128, le=3072)
    normalize: bool = True
```

Demonstrates a second model type focused on configuration rather than generation. `dimensions` is constrained to the realistic range for embedding models.

---

## API Endpoints

### `POST /generate`

**What it does:** Accepts a prompt with generation settings and returns a structured `GenerationResponse`. Internally computes a cost tier based on `max_tokens` and `temperature` — high values mean higher cost.

**Cost tier logic:**
- `high` → `max_tokens > 1000` or `temperature > 1.0`
- `medium` → `max_tokens > 400`
- `low` → everything else

**Request body:**
```json
{
  "prompt": "Summarize the following contract in plain language.",
  "temperature": 0.3,
  "max_tokens": 512,
  "task": "summarize"
}
```

**Response:**
```json
{
  "model": "gpt-4o-mini",
  "task": "summarize",
  "prompt_preview": "Summarize the following contract in plain language.",
  "estimated_cost_tier": "medium"
}
```

**Validation errors to try:**
- `prompt` shorter than 10 characters → 422
- `temperature` of `3.5` (exceeds `le=2.0`) → 422
- `task` of `"rewrite"` (not in `Literal`) → 422
- `prompt` containing "lorem ipsum" → 422 with custom message

---

### `POST /embeddings/config`

**What it does:** Validates an embedding provider configuration and echoes it back. No generation happens — this endpoint is purely a contract check.

**Request body:**
```json
{
  "provider": "openai",
  "dimensions": 1536,
  "normalize": true
}
```

**Response:**
```json
{
  "message": "Embedding configuration accepted.",
  "provider": "openai",
  "dimensions": 1536,
  "normalize": true
}
```

**Validation errors to try:**
- `dimensions` of `64` (below `ge=128`) → 422
- `provider` of `"cohere"` (not in `Literal`) → 422

---

## Run It

```bash
cd Day-03-Pydantic-Validation
uvicorn main:app --reload
```

## Bonus

Try sending invalid values for `temperature`, `max_tokens`, or an empty prompt. Watch how FastAPI returns structured validation errors automatically. Also try passing `"lorem ipsum is a placeholder"` as the prompt to trigger the custom validator.
