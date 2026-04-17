# Day 13: RAG Document Q&A

## What You Will Learn

- How a Retrieval-Augmented Generation pipeline works
- How to retrieve relevant context before answering
- How to design a grounded question-answering API
- How to connect FastAPI to an optional LLM provider

## Concepts

- Retrieval
- Prompt assembly
- Context grounding
- Source citations
- Fallback behavior when external LLM access is unavailable

## Why This Matters In GenAI

RAG is one of the most practical GenAI application patterns. Instead of asking a model to answer from memory, you retrieve relevant documents and generate an answer grounded in that context.

## Run It

```bash
cd Day-13-RAG-Document-QA
uvicorn main:app --reload
```

If `OPENAI_API_KEY` is not set, the example uses a grounded local fallback so you can still understand the architecture.

## Endpoints To Try

- `GET /documents`
- `POST /documents`
- `POST /ask`

## Bonus

Add metadata-based filtering so users can search only one collection, team, or document type.

