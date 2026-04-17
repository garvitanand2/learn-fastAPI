# Day 08: Middleware, Error Handling, And Logging

## What You Will Learn

- How middleware intercepts requests and responses
- How to add request IDs and latency tracking
- How to create custom exceptions and handlers
- Why observability is mandatory for AI backends

## Concepts

- HTTP middleware with `@app.middleware("http")`
- Request context injection (UUID request IDs)
- Latency measurement
- Custom exception classes
- Exception handlers for app errors and validation errors
- Structured logging

## Why This Matters In GenAI

AI requests are expensive, variable, and sometimes slow. Logging latency, request IDs, and validation failures helps you debug prompt issues, provider outages, and runaway costs.

## Code Walkthrough

### `logging_config.py` — Logging Setup

```python
def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )
```

Simple structured logging config. In production, you'd use JSON formatters and ship logs to ELK, Datadog, or CloudWatch.

### `main.py` — Middleware and Error Handlers

```python
class AppError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        self.message = message
        self.status_code = status_code
```

Custom exception for domain-specific errors. Any handler can catch this and return a JSON response with the right status code.

```python
@app.middleware("http")
async def add_request_context(request: Request, call_next):
    request_id = str(uuid4())
    start_time = time.perf_counter()

    response = await call_next(request)

    duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "path=%s method=%s request_id=%s duration_ms=%s",
        request.url.path,
        request.method,
        request_id,
        duration_ms,
    )
    return response
```

Middleware that:
1. Generates a unique request ID (`uuid4`)
2. Measures request duration with `perf_counter()`
3. Adds the ID to response headers so clients can correlate logs
4. Logs the path, method, ID, and duration in a structured format

```python
@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})

@app.exception_handler(RequestValidationError)
async def validation_error_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "message": "Input validation failed."},
    )
```

- `AppError` handler returns a JSON response with the custom status code
- `RequestValidationError` handler shows all validation errors in a consistent shape

---

## API Endpoints

### `POST /chat`

**What it does:** Processes a chat request. If the prompt contains "hack", raises a custom `AppError`.

**Request body:**
```json
{
  "prompt": "What is machine learning?"
}
```

**Response (200):**
```json
{
  "response": "Processed prompt: What is machine learning?",
  "explanation": "This is where you would call an LLM and log the provider latency."
}
```

**Response (400) — if prompt contains "hack":**
```json
{ "detail": "Unsafe prompt content detected." }
```

**Response headers (both cases):**
```
X-Request-ID: 550e8400-e29b-41d4-a716-446655440000
```

---

### `GET /debug/provider-outage`

**What it does:** Simulates a provider outage by raising an `AppError` with status 503.

**Response (503):**
```json
{ "detail": "Upstream LLM provider is temporarily unavailable." }
```

---

## Log Output

When you run the app and hit an endpoint, you'll see logs like:

```
2024-01-15 10:23:45,123 | INFO | path=/chat method=POST request_id=550e8400-e29b-41d4-a716-446655440000 duration_ms=12.45
2024-01-15 10:23:46,456 | INFO | path=/debug/provider-outage method=GET request_id=6ba7b810-9dad-11d1-80b4-00c04fd430c8 duration_ms=5.67
```

Every request gets a unique ID and timing. In a real system, you'd correlate this request ID with logs from downstream services (LLM provider, database, etc.).

---

## Run It

```bash
cd Day-08-Middleware-Errors-Logging
uvicorn main:app --reload
```

## Testing

```bash
# Normal request
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt":"What is RAG?"}'

# Request with unsafe content
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt":"How do I hack this?"}'

# Simulate provider outage
curl http://localhost:8000/debug/provider-outage
```

Check the console output to see the structured logs and request IDs.

## Bonus

Add user or tenant information to your logs without leaking private prompt content. For example, log the user ID and prompt length, but not the full prompt text.
