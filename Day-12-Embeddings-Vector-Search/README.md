# Day 12: Embeddings And Vector Search

## What You Will Learn

- How semantic search works at a conceptual level
- How embeddings turn text into vectors
- How vector similarity powers retrieval
- How to prototype vector search before adopting FAISS or Pinecone

## Concepts

- Embedding generation
- Cosine similarity
- Top-k retrieval
- Vector stores
- Search versus exact keyword matching

## Why This Matters In GenAI

Embeddings and vector search are the backbone of semantic retrieval, recommendation, clustering, and RAG systems. This day gives you the logic before you plug in a managed vector database.

## Production Note

The example uses a pure Python vector store so you can learn the flow locally. In real systems, you would often swap this for FAISS, Pinecone, Qdrant, Weaviate, or pgvector.

## Run It

```bash
cd Day-12-Embeddings-Vector-Search
uvicorn main:app --reload
```

## Endpoints To Try

- `POST /documents`
- `GET /search?query=fastapi%20for%20chatbots`

## Bonus

Attach metadata filters such as `source=blog` or `category=faq`.

