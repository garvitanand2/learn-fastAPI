from pydantic import BaseModel, Field


class DocumentCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=120)
    content: str = Field(..., min_length=20)
    source: str = Field(default="manual", min_length=2, max_length=50)


class DocumentResponse(BaseModel):
    id: int
    title: str
    source: str
    content_preview: str


class Citation(BaseModel):
    id: int
    title: str
    source: str
    score: float


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=5, max_length=500)
    top_k: int = Field(default=3, ge=1, le=5)


class ChatResponse(BaseModel):
    answer: str
    model: str
    citations: list[Citation]


class HealthResponse(BaseModel):
    status: str
    environment: str

