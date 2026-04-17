# Day 15: Capstone GenAI Application

## Project Theme

Build a document-grounded AI chat API using FastAPI.

This capstone brings together the patterns from the earlier days:

- FastAPI routing and validation
- Dependency-friendly modular structure
- Optional LLM integration
- Embedding-based retrieval
- Grounded responses with citations
- Error handling and health checks
- Deployment-ready packaging

## What This Project Demonstrates

- How to structure a small GenAI backend with clean modules
- How to wrap a provider behind a service layer
- How to expose a versioned API
- How to build a lightweight RAG workflow
- How to keep a service runnable even when external model access is unavailable

## Folder Structure

```text
Day-15-Capstone-GenAI-App/
├── README.md
├── project-details.md
├── Dockerfile
├── .env.example
└── app/
    ├── main.py
    ├── api/routes.py
    ├── core/config.py
    ├── data/knowledge_base.py
    ├── models/schemas.py
    └── services/
        ├── embedding_service.py
        ├── llm_service.py
        └── rag_service.py
```

## Run It

```bash
cd Day-15-Capstone-GenAI-App
uvicorn app.main:app --reload
```

## Endpoints

- `GET /health`
- `GET /api/v1/documents`
- `POST /api/v1/documents`
- `POST /api/v1/chat`
- `POST /api/v1/ask`

## Why This Is Portfolio-Worthy

This project looks like a real internal AI service or early-stage product backend. It shows that you understand API architecture, retrieval, service abstraction, grounded generation, and deployment concerns in one project.

## Bonus Directions

- Add JWT auth from Day 07
- Persist documents in PostgreSQL
- Replace the in-memory vector store with FAISS, Qdrant, Pinecone, or pgvector
- Add Redis caching and per-user rate limiting

