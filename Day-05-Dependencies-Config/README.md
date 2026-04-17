# Day 05: Dependency Injection And Configuration

## What You Will Learn

- How FastAPI's `Depends()` system works
- How to load environment-based config with `pydantic-settings`
- How to share service objects cleanly across routes
- How to inject HTTP headers as dependencies
- Why this pattern matters for AI platform code

## Concepts

- `Depends` for declaring reusable dependencies
- `pydantic_settings.BaseSettings` for config loaded from `.env`
- `lru_cache` to avoid re-creating settings on every request
- Service objects as injectable dependencies
- `Annotated` type hints for clean dependency declarations

## Why This Matters In GenAI

Production AI systems need shared clients, API settings, model defaults, request metadata, and provider adapters. Dependency injection keeps these components organised and prevents route functions from becoming messy.

## Code Walkthrough

### `config.py` — Settings

```python
class Settings(BaseSettings):
    app_name: str = "GenAI Gateway"
    environment: str = "development"
    default_model: str = "gpt-4o-mini"
    use_mock_llm: bool = True
    support_email: str = "team@example.com"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

@lru_cache
def get_settings() -> Settings:
    return Settings()
```

`BaseSettings` reads values from environment variables or a `.env` file and merges them with defaults. `lru_cache` ensures `Settings()` is only constructed once per process — using `Depends(get_settings)` in multiple routes does not re-read the env file on every request.

### `main.py` — Dependency Wiring

```python
class FakeLLMService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def generate(self, prompt: str, workspace_id: str) -> dict[str, str]:
        answer = f"[{self.settings.default_model}] Workspace={workspace_id} :: {prompt[:80]}"
        return {"response": answer}
```

`FakeLLMService` simulates the structure of a real LLM client. It is constructed with settings injected at dependency resolution time rather than imported as a global. This makes it easy to swap for a real provider client or a test double.

```python
def get_workspace_id(x_workspace_id: Annotated[str | None, Header()] = None) -> str:
    return x_workspace_id or "demo-workspace"
```

`get_workspace_id` reads the `X-Workspace-Id` request header. If the header is absent, it falls back to `"demo-workspace"`. This pattern is common in multi-tenant AI platforms.

```python
def get_llm_service(settings: Annotated[Settings, Depends(get_settings)]) -> FakeLLMService:
    return FakeLLMService(settings=settings)
```

`get_llm_service` depends on `get_settings`, demonstrating that dependencies can themselves have dependencies — FastAPI resolves the full dependency graph automatically.

---

## API Endpoints

### `GET /settings`

**What it does:** Exposes the current application configuration. Useful for debugging and confirming which environment or model is active. Uses `Depends(get_settings)` to inject the cached `Settings` object.

**Response:**
```json
{
  "app_name": "GenAI Gateway",
  "environment": "development",
  "default_model": "gpt-4o-mini",
  "use_mock_llm": true
}
```

---

### `POST /generate`

**What it does:** Accepts a prompt and returns a mock LLM response that includes the workspace ID and model name. Demonstrates layered dependency injection: the route depends on both `get_workspace_id` (from the header) and `get_llm_service` (which itself depends on `get_settings`).

**Request body:**
```json
{ "prompt": "Explain what a vector database is." }
```

**Request header (optional):**
```
X-Workspace-Id: my-team
```

**Response:**
```json
{
  "workspace_id": "my-team",
  "model": "gpt-4o-mini",
  "generated_text": "[gpt-4o-mini] Workspace=my-team :: Explain what a vector database is."
}
```

---

## Files

- `config.py` — `Settings` class and cached `get_settings()` factory
- `main.py` — FastAPI app with dependency-injected routes

## Run It

```bash
cd Day-05-Dependencies-Config
uvicorn main:app --reload
```

## Bonus

Create a local `.env` file and override the default model or environment name:

```env
DEFAULT_MODEL=claude-3-5-sonnet
ENVIRONMENT=staging
```

Restart the server and hit `GET /settings` to see the overrides take effect without changing any code.
