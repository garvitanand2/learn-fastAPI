from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    app_version: str = "1.0.0"
    service_name: str = "genai-production-api"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
state = {"ready": False}


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Startup checks are where you would verify DB, cache, and provider connectivity.
    state["ready"] = True
    yield
    state["ready"] = False


app = FastAPI(title="Day 14 - Production and Deployment", lifespan=lifespan)


class VersionResponse(BaseModel):
    service_name: str
    environment: str
    version: str


@app.get("/health/liveness")
async def liveness() -> dict[str, str]:
    return {"status": "alive"}


@app.get("/health/readiness")
async def readiness() -> dict[str, bool]:
    return {"ready": state["ready"]}


@app.get("/version", response_model=VersionResponse)
async def version() -> VersionResponse:
    return VersionResponse(
        service_name=settings.service_name,
        environment=settings.app_env,
        version=settings.app_version,
    )

