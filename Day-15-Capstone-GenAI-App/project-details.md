# Capstone Project Details

## Project Name

Document Chat API

## Problem Statement

Teams often need an internal AI assistant that can answer questions from project notes, policies, onboarding docs, or support knowledge. A general model alone may hallucinate or miss company-specific context. This project solves that by retrieving relevant documents before generating an answer.

## Core Features

1. Document ingestion endpoint
2. Semantic retrieval over stored knowledge
3. Chat and Q&A endpoints
4. Optional OpenAI-compatible model integration
5. Fallback grounded answer path when an external model is unavailable
6. Health endpoint for deployment checks

## Architecture

- `api`: route definitions and HTTP contracts
- `models`: request and response schemas
- `services`: embedding, generation, and orchestration logic
- `data`: in-memory knowledge base for this demo
- `core`: environment-driven configuration

## Interview Talking Points

- Why the LLM service is abstracted behind a class
- Why retrieval is separated from generation
- How you would replace in-memory storage in production
- Where auth, caching, and observability would fit next

## Next Production Improvements

1. Add JWT auth and role-based access
2. Persist chat history in a database
3. Add structured logging and request IDs
4. Add Redis caching for repeated questions
5. Add streaming token responses for chat UX

