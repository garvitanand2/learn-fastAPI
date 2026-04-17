from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException

from app.core.config import get_settings
from app.data.knowledge_base import KnowledgeBase
from app.models.schemas import (
    ChatRequest,
    ChatResponse,
    Citation,
    DocumentCreate,
    DocumentResponse,
)
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.services.rag_service import RAGService


settings = get_settings()
embedding_service = EmbeddingService()
knowledge_base = KnowledgeBase(embedding_service=embedding_service)
llm_service = LLMService(settings=settings)
rag_service = RAGService(knowledge_base=knowledge_base, llm_service=llm_service)

router = APIRouter(prefix="/api/v1", tags=["Document Chat API"])


def bootstrap_documents() -> None:
    if knowledge_base.list_documents():
        return

    knowledge_base.add_document(
        title="FastAPI For LLM Gateways",
        content="FastAPI is commonly used as the HTTP layer for chat APIs, prompt endpoints, and model wrappers.",
        source="architecture",
    )
    knowledge_base.add_document(
        title="RAG Basics",
        content="RAG improves reliability by retrieving relevant documents and grounding the model with external context before generation.",
        source="genai-guide",
    )
    knowledge_base.add_document(
        title="Production API Design",
        content="Production AI APIs need auth, logging, caching, rate limits, and deployment-ready health checks.",
        source="ops-guide",
    )


def verify_api_key(x_api_key: Annotated[str | None, Header()] = None) -> None:
    if settings.service_api_key and x_api_key != settings.service_api_key:
        raise HTTPException(status_code=401, detail="Invalid API key.")


@router.get("/documents", response_model=list[DocumentResponse], dependencies=[Depends(verify_api_key)])
async def list_documents() -> list[DocumentResponse]:
    return [
        DocumentResponse(
            id=document.id,
            title=document.title,
            source=document.source,
            content_preview=document.content[:100],
        )
        for document in knowledge_base.list_documents()
    ]


@router.post("/documents", response_model=DocumentResponse, status_code=201, dependencies=[Depends(verify_api_key)])
async def create_document(payload: DocumentCreate) -> DocumentResponse:
    document = knowledge_base.add_document(
        title=payload.title,
        content=payload.content,
        source=payload.source,
    )
    return DocumentResponse(
        id=document.id,
        title=document.title,
        source=document.source,
        content_preview=document.content[:100],
    )


@router.post("/chat", response_model=ChatResponse, dependencies=[Depends(verify_api_key)])
async def chat(payload: ChatRequest) -> ChatResponse:
    result = await rag_service.answer(question=payload.message, top_k=payload.top_k)
    return ChatResponse(
        answer=result["answer"],
        model=result["model"],
        citations=[Citation(**citation) for citation in result["citations"]],
    )


@router.post("/ask", response_model=ChatResponse, dependencies=[Depends(verify_api_key)])
async def ask_question(payload: ChatRequest) -> ChatResponse:
    result = await rag_service.answer(question=payload.message, top_k=payload.top_k)
    return ChatResponse(
        answer=result["answer"],
        model=result["model"],
        citations=[Citation(**citation) for citation in result["citations"]],
    )

