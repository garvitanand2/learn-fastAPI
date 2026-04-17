# Day 15: Capstone GenAI Application

## Project Theme

Build a production-ready document-grounded AI chat API using FastAPI.

This capstone brings together all the patterns from the earlier days:

- FastAPI routing and validation
- Dependency-friendly modular structure
- Optional LLM integration with graceful fallback
- Embedding-based retrieval
- Grounded responses with citations
- Error handling and structured logging
- Deployment-ready packaging

## What This Project Demonstrates

- How to structure a small GenAI backend with clean, testable modules
- How to wrap a provider (OpenAI) behind a service layer
- How to expose a versioned API (`/api/v1`)
- How to build a lightweight RAG workflow
- How to keep a service runnable even when external model access is unavailable

## Project Architecture

```text
Day-15-Capstone-GenAI-App/
├── README.md
├── Dockerfile
├── .env.example
└── app/
    ├── main.py                      # FastAPI app with lifecycle management
    ├── api/
    │   └── routes.py                # V1 API endpoints
    ├── core/
    │   └── config.py                # Settings and configuration
    ├── data/
    │   └── knowledge_base.py         # Document storage and embedding
    ├── models/
    │   └── schemas.py               # Pydantic models for request/response
    └── services/
        ├── embedding_service.py     # Embedding generation
        ├── llm_service.py           # LLM provider wrapper
        └── rag_service.py           # RAG orchestration
```

## Code Walkthrough

### `main.py` — App and Lifecycle

```python
@asynccontextmanager
async def lifespan(_: FastAPI):
    bootstrap_documents()
    logger.info("Capstone service started in %s mode", settings.app_env)
    yield
    logger.info("Capstone service stopped")

app = FastAPI(title=settings.app_name, lifespan=lifespan, version="1.0.0")
app.include_router(router)
```

- On startup, `bootstrap_documents()` loads seed data into the knowledge base
- The app includes a versioned router (`/api/v1`)
- Exception handlers for validation errors and unhandled exceptions

### `core/config.py` — Configuration

```python
class Settings(BaseSettings):
    app_name: str = "Document Chat API"
    app_env: str = "development"
    service_api_key: str = ""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

def get_settings() -> Settings:
    return Settings()
```

All configuration is environment-driven and cached.

### `models/schemas.py` — Request/Response Models

```python
class DocumentCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=120)
    content: str = Field(..., min_length=20)
    source: str = Field(default="manual", min_length=2, max_length=50)

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=5, max_length=500)
    top_k: int = Field(default=3, ge=1, le=5)

class ChatResponse(BaseModel):
    answer: str
    model: str
    citations: list[Citation]
```

Strict validation on all inputs and consistent output shapes.

### `data/knowledge_base.py` — Document Storage

```python
class KnowledgeBase:
    def __init__(self, embedding_service: EmbeddingService) -> None:
        self.embedding_service = embedding_service
        self.documents: list[StoredDocument] = []
        self.next_id = 1

    def add_document(self, title: str, content: str, source: str) -> StoredDocument:
        document = StoredDocument(
            id=self.next_id,
            title=title,
            content=content,
            source=source,
            embedding=self.embedding_service.embed(content),
        )
        self.documents.append(document)
        self.next_id += 1
        return document

    def search(self, query: str, top_k: int = 3) -> list[dict[str, object]]:
        query_embedding = self.embedding_service.embed(query)
        scored = [
            {
                "id": doc.id,
                "title": doc.title,
                "content": doc.content,
                "source": doc.source,
                "score": cosine_similarity(query_embedding, doc.embedding),
            }
            for doc in self.documents
        ]
        return sorted(scored, key=lambda x: x["score"], reverse=True)[:top_k]
```

The knowledge base is the vector store. It delegates embedding to `EmbeddingService`.

### `services/embedding_service.py` — Embeddings

```python
class EmbeddingService:
    def embed(self, text: str) -> list[float]:
        digest = hashlib.sha256(text.encode()).digest()[:12]
        return [round(byte / 255, 4) for byte in digest]
```

In production, this would call OpenAI, Cohere, or a local model. For learning, SHA256 is deterministic.

### `services/llm_service.py` — LLM Provider

```python
class LLMService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    async def answer_with_context(self, question: str, context: str) -> dict[str, str]:
        if not self.api_key:
            return {
                "answer": f"Local fallback: {context[:200]}",
                "model": self.model,
            }

        headers = {"Authorization": f"Bearer {self.api_key}"}
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "Answer only from the supplied context. Mention uncertainty if context is weak.",
                },
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
            ],
            "temperature": 0.1,
        }

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    headers=headers,
                )
                response.raise_for_status()
                body = response.json()
                return {
                    "answer": body["choices"][0]["message"]["content"],
                    "model": self.model,
                }
        except httpx.HTTPError:
            return {
                "answer": f"Provider error. Fallback context: {context[:200]}",
                "model": self.model,
            }
```

Wraps the OpenAI API with graceful fallbacks.

### `services/rag_service.py` — RAG Orchestration

```python
class RAGService:
    def __init__(self, knowledge_base: KnowledgeBase, llm_service: LLMService) -> None:
        self.knowledge_base = knowledge_base
        self.llm_service = llm_service

    async def answer(self, question: str, top_k: int = 3) -> dict[str, object]:
        matches = self.knowledge_base.search(query=question, top_k=top_k)
        context = "\n".join(
            f"[{match['title']} | {match['source']}] {match['content']}" for match in matches
        )
        generation = await self.llm_service.answer_with_context(question=question, context=context)
        citations = [
            {
                "id": match["id"],
                "title": match["title"],
                "source": match["source"],
                "score": match["score"],
            }
            for match in matches
        ]
        return {
            "answer": generation["answer"],
            "model": generation["model"],
            "citations": citations,
        }
```

Orchestrates the full RAG pipeline: retrieve → assemble → generate → cite.

### `api/routes.py` — API Endpoints

```python
router = APIRouter(prefix="/api/v1", tags=["Document Chat API"])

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
    document = knowledge_base.add_document(...)
    return DocumentResponse(...)

@router.post("/chat", response_model=ChatResponse, dependencies=[Depends(verify_api_key)])
async def chat(payload: ChatRequest) -> ChatResponse:
    result = await rag_service.answer(question=payload.message, top_k=payload.top_k)
    return ChatResponse(...)
```

All endpoints are in `/api/v1` and protected by optional API key validation.

---

## API Endpoints

### `GET /health`

**Response:**
```json
{ "status": "ok", "environment": "development" }
```

---

### `GET /api/v1/documents`

**Headers (optional):**
```
X-API-Key: your-secret-key
```

**Response:**
```json
[
  {
    "id": 1,
    "title": "FastAPI For LLM Gateways",
    "source": "architecture",
    "content_preview": "FastAPI is commonly used as the HTTP layer..."
  }
]
```

---

### `POST /api/v1/documents`

**Request body:**
```json
{
  "title": "Vector Search Basics",
  "content": "Vector search uses embeddings to find semantically similar documents...",
  "source": "tutorial"
}
```

**Response (201):**
```json
{
  "id": 4,
  "title": "Vector Search Basics",
  "source": "tutorial",
  "content_preview": "Vector search uses embeddings to find semantically..."
}
```

---

### `POST /api/v1/chat` or `POST /api/v1/ask`

**Request body:**
```json
{
  "message": "What is FastAPI used for?",
  "top_k": 3
}
```

**Response:**
```json
{
  "answer": "FastAPI is commonly used as the HTTP layer for chat APIs, prompt endpoints, and model wrappers due to its speed, type safety, and automatic documentation.",
  "model": "gpt-4o-mini",
  "citations": [
    {
      "id": 1,
      "title": "FastAPI For LLM Gateways",
      "source": "architecture",
      "score": 0.92
    }
  ]
}
```

---

## Run It

```bash
cd Day-15-Capstone-GenAI-App
uvicorn app.main:app --reload
```

## Why This Is Portfolio-Worthy

This project looks like a real internal AI service or early-stage product backend. It demonstrates:

1. **API Architecture** — clean routing, versioning, validation
2. **Retrieval** — vector search with semantic ranking
3. **Service Abstraction** — embedding, LLM, and RAG services are decoupled
4. **Grounded Generation** — answers cite sources
5. **Deployment Concerns** — health checks, lifespan management, graceful fallbacks
6. **Production Patterns** — modular structure, testable components, environment-driven config

## Bonus Directions

- Add JWT auth from Day 07 to protect sensitive endpoints
- Persist documents in PostgreSQL instead of memory
- Replace the in-memory vector store with FAISS, Qdrant, Pinecone, or pgvector
- Add Redis caching and per-user rate limiting
- Implement streaming responses for `/chat`
- Add request ID tracking and structured logging
- Deploy to AWS Lambda, Google Cloud Run, or Azure Container Apps

## Testing

```bash
# List documents
curl http://localhost:8000/api/v1/documents

# Add a document
curl -X POST http://localhost:8000/api/v1/documents \
  -H "Content-Type: application/json" \
  -d '{"title":"Custom Doc","content":"This is a custom document about FastAPI and AI.","source":"custom"}'

# Ask a question
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"How is FastAPI used for AI?","top_k":2}'
```

Explore `/docs` for the interactive Swagger UI.
