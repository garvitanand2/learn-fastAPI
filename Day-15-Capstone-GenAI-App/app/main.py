import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.routes import bootstrap_documents, router
from app.core.config import get_settings
from app.models.schemas import HealthResponse


logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    bootstrap_documents()
    logger.info("Capstone service started in %s mode", settings.app_env)
    yield
    logger.info("Capstone service stopped")


app = FastAPI(title=settings.app_name, lifespan=lifespan, version="1.0.0")
app.include_router(router)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "message": "Validation failed for the incoming request."},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error."})


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "message": "Document Chat API is running.",
        "docs": "/docs",
        "api_base": "/api/v1",
    }


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok", environment=settings.app_env)

