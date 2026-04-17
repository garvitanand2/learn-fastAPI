# Day 05: Dependency Injection And Configuration

## What You Will Learn

- How FastAPI dependency injection works
- How to share config and services cleanly
- How to inject headers, settings, and reusable components
- Why this pattern matters for AI platform code

## Concepts

- `Depends`
- Reusable service objects
- Environment-driven configuration
- Layered dependencies
- Testability and separation of concerns

## Why This Matters In GenAI

Production AI systems need shared clients, API settings, model defaults, request metadata, and provider adapters. Dependency injection keeps these components organized and prevents route functions from becoming messy.

## Run It

```bash
cd Day-05-Dependencies-Config
uvicorn main:app --reload
```

## Endpoints To Try

- `GET /settings`
- `POST /generate`

## Bonus

Create a local `.env` file and override the default model or environment name.

