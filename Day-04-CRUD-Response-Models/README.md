# Day 04: CRUD And Response Models

## What You Will Learn

- How to build CRUD endpoints in FastAPI
- How to model create, update, and response schemas
- How to raise HTTP errors correctly
- How CRUD patterns map to AI product backends

## Concepts

- `POST`, `GET`, `PATCH`, and `DELETE`
- Separate input and output models
- `HTTPException`
- In-memory state for learning
- API design for stored prompts or knowledge entries

## Why This Matters In GenAI

Many AI systems store reusable prompt templates, evaluation datasets, agent definitions, and knowledge documents. CRUD endpoints are the foundation for managing those assets safely.

## Run It

```bash
cd Day-04-CRUD-Response-Models
uvicorn app:app --reload
```

## Endpoints To Try

- `POST /documents`
- `GET /documents`
- `PATCH /documents/1`
- `DELETE /documents/1`

## Bonus

Add a `search` query parameter to filter documents by title or tag.

