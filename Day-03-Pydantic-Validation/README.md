# Day 03: Pydantic And Validation

## What You Will Learn

- How to define request models
- How to validate API inputs
- How to control API outputs with response models
- Why data contracts are critical for AI APIs

## Concepts

- Pydantic models
- Field constraints
- Custom validation
- Response models
- Typed API contracts

## Why This Matters In GenAI

Prompt requests, generation settings, and embedding inputs all need strong validation. Without it, users can send malformed requests, cause costly failures, or trigger poor model behavior. Pydantic helps your API reject bad inputs early.

## Run It

```bash
cd Day-03-Pydantic-Validation
uvicorn main:app --reload
```

## Endpoints To Try

- `POST /generate`
- `POST /embeddings/config`

## Bonus

Try sending invalid values for `temperature`, `max_tokens`, or an empty prompt. Watch how FastAPI returns structured validation errors automatically.

