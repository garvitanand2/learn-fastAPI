# Day 01: Introduction To FastAPI

## What You Will Learn

- What FastAPI is and why people use it
- How to create your first FastAPI application
- How automatic API docs work
- How to think of FastAPI as an API layer for AI systems

## Concepts

- ASGI and why FastAPI feels fast
- Path operation functions
- JSON responses
- Interactive documentation
- Application metadata

## Why This Matters In GenAI

Most GenAI products do not expose raw model calls directly. They usually place a backend service in front of the model. FastAPI is a popular choice for that layer because it is quick to build, type-friendly, and easy to document for frontend teams and other backend services.

## Files

- `main.py`: first FastAPI app
- `assignment.md`: mini task for practice

## Run It

```bash
cd Day-01-Introduction
uvicorn main:app --reload
```

## Endpoints To Try

- `GET /`
- `GET /health`
- `GET /status`

## Bonus

Explore `/docs` and notice how FastAPI generates an API contract without extra tooling. In GenAI teams, that reduces friction when multiple services need to call your API.

