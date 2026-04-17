from fastapi import FastAPI
from pydantic import BaseModel


app = FastAPI(
    title="Day 01 - FastAPI Introduction",
    description="A minimal FastAPI app that acts like the first layer of a GenAI backend.",
    version="1.0.0",
)


class CourseStatus(BaseModel):
    course: str
    focus_area: str
    day: int
    ready: bool


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "message": "Welcome to FastAPI GenAI Mastery.",
        "next_step": "Open /docs to inspect the generated API documentation.",
    }


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/status", response_model=CourseStatus)
async def status() -> CourseStatus:
    # Returning a model here shows why typed responses are useful for clients.
    return CourseStatus(
        course="FastAPI GenAI Mastery",
        focus_area="Backend foundations for AI applications",
        day=1,
        ready=True,
    )

