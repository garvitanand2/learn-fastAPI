from enum import Enum
from fastapi import FastAPI, Path, Query
from typing import Optional

app = FastAPI(title="Day 02 - Routing and Requests")


class Provider(str, Enum):
    openai = "openai"
    anthropic = "anthropic"
    google = "google"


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


@app.get("/providers/{provider}/models")
async def list_models(
    provider: Provider,
    limit: int = Query(default=5, ge=1, le=10),
    premium_only: bool = Query(default=False),
) -> dict[str, object]:
    models = MODEL_CATALOG[provider.value][:limit]

    if premium_only:
        models = [model for model in models if "mini" not in model and "haiku" not in model]

    return {"provider": provider, "models": models, "count": len(models)}


@app.get("/prompts/{prompt_id}")
async def get_prompt(
    prompt_id: int = Path(..., gt=0, description="A positive prompt identifier."),
    include_template: bool = Query(default=False),
) -> dict[str, object]:
    prompt = PROMPTS.get(prompt_id)
    if not prompt:
        return {"error": "Prompt not found"}

    response: dict[str, object] = {"prompt_id": prompt_id, "prompt": prompt}
    if include_template:
        response["template"] = "You are a helpful AI assistant. Use the provided context."
    return response


@app.get("/search")
async def search_prompts(
    q: str = Query(..., min_length=2),
    tag: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=25),
) -> dict[str, object]:
    results = [
        {"prompt_id": prompt_id, **prompt}
        for prompt_id, prompt in PROMPTS.items()
        if q.lower() in prompt["name"] and (tag is None or prompt["tag"] == tag)
    ]

    sliced_results = results[skip : skip + limit]
    return {"query": q, "results": sliced_results, "total": len(results)}

