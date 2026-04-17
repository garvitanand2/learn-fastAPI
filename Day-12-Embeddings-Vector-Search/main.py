from fastapi import FastAPI
from pydantic import BaseModel, Field

from vector_store import SimpleVectorStore


app = FastAPI(title="Day 12 - Embeddings and Vector Search")
vector_store = SimpleVectorStore()


class DocumentRequest(BaseModel):
    text: str = Field(..., min_length=10)
    source: str = Field(default="manual")


vector_store.add_document("FastAPI is often used to build APIs for LLM-powered chat services.", {"source": "course"})
vector_store.add_document("Embeddings let us compare the semantic meaning of text, not just exact words.", {"source": "course"})
vector_store.add_document("RAG combines retrieval with generation to ground model responses in external knowledge.", {"source": "course"})


@app.post("/documents", status_code=201)
async def add_document(payload: DocumentRequest) -> dict[str, object]:
    document = vector_store.add_document(payload.text, {"source": payload.source})
    return {"id": document.id, "text": document.text, "metadata": document.metadata}


@app.get("/search")
async def search(query: str, top_k: int = 3) -> dict[str, object]:
    return {"query": query, "matches": vector_store.search(query=query, top_k=top_k)}

