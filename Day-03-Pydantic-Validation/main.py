from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator


app = FastAPI(title="Day 03 - Pydantic and Validation")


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


class GenerationResponse(BaseModel):
    model: str
    task: str
    prompt_preview: str
    estimated_cost_tier: Literal["low", "medium", "high"]


class EmbeddingConfig(BaseModel):
    provider: Literal["openai", "voyage", "local"]
    dimensions: int = Field(..., ge=128, le=3072)
    normalize: bool = True


@app.post("/generate", response_model=GenerationResponse)
async def generate(request: PromptRequest) -> GenerationResponse:
    if request.max_tokens > 1000 or request.temperature > 1.0:
        cost_tier: Literal["low", "medium", "high"] = "high"
    elif request.max_tokens > 400:
        cost_tier = "medium"
    else:
        cost_tier = "low"

    # We return a controlled response model so clients get a predictable shape.
    return GenerationResponse(
        model="gpt-4o-mini",
        task=request.task,
        prompt_preview=request.prompt[:80],
        estimated_cost_tier=cost_tier,
    )


@app.post("/embeddings/config")
async def validate_embedding_config(config: EmbeddingConfig) -> dict[str, object]:
    return {
        "message": "Embedding configuration accepted.",
        "provider": config.provider,
        "dimensions": config.dimensions,
        "normalize": config.normalize,
    }

