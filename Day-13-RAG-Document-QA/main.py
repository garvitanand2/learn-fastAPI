from fastapi import FastAPI
from pydantic import BaseModel, Field

from rag_service import RAGService


app = FastAPI(title="Day 13 - RAG Document Q&A")
rag_service = RAGService()

rag_service.add_document(
    "FastAPI is a strong choice for LLM gateways because it supports async I/O, validation, and automatic docs.",
    source="architecture-notes",
)
rag_service.add_document(
    "RAG retrieves relevant context before generation so answers can be grounded in your own documents.",
    source="rag-guide",
)
rag_service.add_document(
    "Caching repeated prompts and embeddings helps reduce latency and external model cost.",
    source="ops-guide",
)


class DocumentRequest(BaseModel):
    text: str = Field(..., min_length=10)
    source: str = Field(..., min_length=2)


class QuestionRequest(BaseModel):
    question: str = Field(..., min_length=5)
    top_k: int = Field(default=3, ge=1, le=5)


@app.get("/documents")
async def list_documents() -> dict[str, object]:
    return {"documents": rag_service.list_documents()}


@app.post("/documents", status_code=201)
async def create_document(payload: DocumentRequest) -> dict[str, object]:
    return rag_service.add_document(text=payload.text, source=payload.source)


@app.post("/ask")
async def ask_question(payload: QuestionRequest) -> dict[str, object]:
    result = await rag_service.answer(question=payload.question, top_k=payload.top_k)
    return {"question": payload.question, **result}

