from typing import Annotated

from fastapi import Depends, FastAPI, Header
from pydantic import BaseModel, Field

from config import Settings, get_settings


app = FastAPI(title="Day 05 - Dependencies and Config")


class GenerationRequest(BaseModel):
    prompt: str = Field(..., min_length=10)


class FakeLLMService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def generate(self, prompt: str, workspace_id: str) -> dict[str, str]:
        # A service object is easier to swap for a real provider client later.
        answer = f"[{self.settings.default_model}] Workspace={workspace_id} :: {prompt[:80]}"
        return {"response": answer}


def get_workspace_id(x_workspace_id: Annotated[str | None, Header()] = None) -> str:
    return x_workspace_id or "demo-workspace"


def get_llm_service(settings: Annotated[Settings, Depends(get_settings)]) -> FakeLLMService:
    return FakeLLMService(settings=settings)


@app.get("/settings")
async def show_settings(settings: Annotated[Settings, Depends(get_settings)]) -> dict[str, str | bool]:
    return {
        "app_name": settings.app_name,
        "environment": settings.environment,
        "default_model": settings.default_model,
        "use_mock_llm": settings.use_mock_llm,
    }


@app.post("/generate")
async def generate(
    payload: GenerationRequest,
    workspace_id: Annotated[str, Depends(get_workspace_id)],
    llm_service: Annotated[FakeLLMService, Depends(get_llm_service)],
) -> dict[str, str]:
    result = llm_service.generate(prompt=payload.prompt, workspace_id=workspace_id)
    return {
        "workspace_id": workspace_id,
        "model": llm_service.settings.default_model,
        "generated_text": result["response"],
    }

