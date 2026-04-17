# Day 08: Middleware, Error Handling, And Logging

## What You Will Learn

- How middleware intercepts requests and responses
- How to add request IDs and latency tracking
- How to create custom exceptions and handlers
- Why observability is mandatory for AI backends

## Concepts

- HTTP middleware
- Structured logging basics
- Custom exception classes
- Validation error handling
- Operational visibility

## Why This Matters In GenAI

AI requests are expensive, variable, and sometimes slow. Logging latency, request IDs, and validation failures helps you debug prompt issues, provider outages, and runaway costs.

## Run It

```bash
cd Day-08-Middleware-Errors-Logging
uvicorn main:app --reload
```

## Endpoints To Try

- `POST /chat`
- `GET /debug/provider-outage`

## Bonus

Add user or tenant information to your logs without leaking private prompt content.

