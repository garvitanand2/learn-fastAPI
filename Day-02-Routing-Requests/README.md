# Day 02: Routing, Path Params, And Query Params

## What You Will Learn

- How to create multiple endpoints
- How to use path parameters
- How to use query parameters for filtering
- How to model routing patterns that show up in AI APIs

## Concepts

- Path parameters
- Query parameters
- Validation using `Path` and `Query`
- Enum-based routes
- Simple filtering and pagination patterns

## Why This Matters In GenAI

Real AI APIs often route by provider, model, team, or workspace. Query parameters are also common for prompt search, dataset filtering, pagination, and retrieval configuration. Strong routing conventions make backend systems easier to evolve.

## Run It

```bash
cd Day-02-Routing-Requests
uvicorn app:app --reload
```

## Endpoints To Try

- `GET /providers/openai/models`
- `GET /prompts/1`
- `GET /search?q=rag&tag=retrieval`

## Bonus

Add a new provider enum such as `mistral` or `groq` and update the fake model catalog.

