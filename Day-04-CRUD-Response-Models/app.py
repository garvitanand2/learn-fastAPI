from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


app = FastAPI(title="Day 04 - CRUD and Response Models")


class DocumentCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    content: str = Field(..., min_length=10)
    tag: Literal["policy", "faq", "prompt", "guide"]


class DocumentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=100)
    content: str | None = Field(default=None, min_length=10)
    tag: Literal["policy", "faq", "prompt", "guide"] | None = None


class DocumentPublic(BaseModel):
    id: int
    title: str
    tag: str
    content_preview: str


documents: dict[int, DocumentCreate] = {}
next_id = 1


@app.post("/documents", response_model=DocumentPublic, status_code=201)
async def create_document(payload: DocumentCreate) -> DocumentPublic:
    global next_id

    document_id = next_id
    documents[document_id] = payload
    next_id += 1

    return DocumentPublic(
        id=document_id,
        title=payload.title,
        tag=payload.tag,
        content_preview=payload.content[:60],
    )


@app.get("/documents", response_model=list[DocumentPublic])
async def list_documents() -> list[DocumentPublic]:
    return [
        DocumentPublic(
            id=document_id,
            title=document.title,
            tag=document.tag,
            content_preview=document.content[:60],
        )
        for document_id, document in documents.items()
    ]


@app.get("/documents/{document_id}", response_model=DocumentCreate)
async def get_document(document_id: int) -> DocumentCreate:
    document = documents.get(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")
    return document


@app.patch("/documents/{document_id}", response_model=DocumentPublic)
async def update_document(document_id: int, payload: DocumentUpdate) -> DocumentPublic:
    document = documents.get(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")

    updated_document = document.model_copy(update=payload.model_dump(exclude_none=True))
    documents[document_id] = updated_document

    return DocumentPublic(
        id=document_id,
        title=updated_document.title,
        tag=updated_document.tag,
        content_preview=updated_document.content[:60],
    )


@app.delete("/documents/{document_id}", status_code=204)
async def delete_document(document_id: int) -> None:
    if document_id not in documents:
        raise HTTPException(status_code=404, detail="Document not found.")
    del documents[document_id]

