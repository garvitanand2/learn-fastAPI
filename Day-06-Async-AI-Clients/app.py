import asyncio

from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

from ai_client import LLMProviderClient


app = FastAPI(title="Day 06 - Async AI Clients")


class CompletionRequest(BaseModel):
    prompt: str = Field(..., min_length=10)
    model: str | None = None


class BatchCompletionRequest(BaseModel):
    prompts: list[str] = Field(..., min_length=1, max_length=5)
    model: str | None = None


def get_llm_client() -> LLMProviderClient:
    return LLMProviderClient()


@app.post("/llm/complete")
async def complete(
    payload: CompletionRequest,
    client: LLMProviderClient = Depends(get_llm_client),
) -> dict[str, str]:
    return await client.complete(prompt=payload.prompt, model=payload.model)


@app.post("/llm/batch")
async def complete_batch(
    payload: BatchCompletionRequest,
    client: LLMProviderClient = Depends(get_llm_client),
) -> dict[str, object]:
    tasks = [client.complete(prompt=prompt, model=payload.model) for prompt in payload.prompts]
    results = await asyncio.gather(*tasks)
    return {"count": len(results), "results": results}

