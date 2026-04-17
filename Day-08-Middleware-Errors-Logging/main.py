import logging
import time
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from logging_config import configure_logging


configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="Day 08 - Middleware, Errors, and Logging")


class AppError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        self.message = message
        self.status_code = status_code


class ChatRequest(BaseModel):
    prompt: str = Field(..., min_length=10, max_length=500)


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


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.exception_handler(RequestValidationError)
async def validation_error_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "message": "Input validation failed."},
    )


@app.post("/chat")
async def chat(payload: ChatRequest) -> dict[str, str]:
    if "hack" in payload.prompt.lower():
        raise AppError("Unsafe prompt content detected.", status_code=400)

    return {
        "response": f"Processed prompt: {payload.prompt[:120]}",
        "explanation": "This is where you would call an LLM and log the provider latency.",
    }


@app.get("/debug/provider-outage")
async def simulate_provider_outage() -> dict[str, str]:
    raise AppError("Upstream LLM provider is temporarily unavailable.", status_code=503)

