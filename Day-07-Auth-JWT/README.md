# Day 07: Authentication With JWT

## What You Will Learn

- How token-based authentication works
- How to issue and validate JWT access tokens
- How to protect FastAPI routes
- Why auth matters for AI systems with usage limits and private data

## Concepts

- OAuth2 password flow basics
- JWT structure
- Password verification
- Protected routes
- Current-user dependencies

## Why This Matters In GenAI

AI endpoints can be expensive and sensitive. Authentication helps you restrict access, attribute usage, protect private documents, and prepare for billing or quota features.

## Run It

```bash
cd Day-07-Auth-JWT
uvicorn main:app --reload
```

## Endpoints To Try

- `POST /auth/register`
- `POST /auth/token`
- `GET /me`
- `POST /secure/generate`

## Bonus

Add a `role` field such as `admin`, `developer`, or `viewer`, then use it to restrict one endpoint.

