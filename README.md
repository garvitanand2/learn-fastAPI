# FastAPI GenAI Mastery

A 15-day, GitHub-ready roadmap to learn FastAPI from beginner to advanced level with a strong GenAI and LLM engineering focus.

This repository is designed for aspiring backend engineers, AI application developers, and GenAI platform builders who want to learn FastAPI the way it is used in real systems: model gateways, chat backends, embedding pipelines, RAG APIs, ingestion jobs, and production deployments.

## Course Overview

By the end of this repository, you will know how to:

- Build clean FastAPI applications from scratch
- Design request and response contracts using Pydantic
- Write modular APIs using dependencies, middleware, and services
- Secure AI endpoints with JWT authentication
- Handle async workflows, streaming, WebSockets, and background jobs
- Add caching, rate limiting, logging, and production safeguards
- Integrate FastAPI with LLM APIs, embeddings, and vector search
- Build a small RAG system and a deployment-ready GenAI capstone

## Learning Objectives

- Become industry-ready in FastAPI for backend and AI API roles
- Understand how FastAPI is used in GenAI products and internal platforms
- Learn production-minded API design instead of toy examples only
- Build a portfolio-worthy capstone that demonstrates backend + AI skills

## Prerequisites

- Basic Python knowledge
- Comfort with functions, classes, and virtual environments
- Curiosity about APIs, LLMs, or backend systems

Helpful but not mandatory:

- Basic HTTP knowledge
- Familiarity with JSON and REST
- Some exposure to AI APIs such as OpenAI, Anthropic, or embeddings

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## How To Run FastAPI Apps

Each day is intentionally self-contained. Move into a folder, then run the local app from there:

```bash
cd Day-01-Introduction
uvicorn main:app --reload
```

Another example:

```bash
cd Day-06-Async-AI-Clients
uvicorn app:app --reload
```

Open the interactive docs after starting an app:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Why FastAPI Matters For GenAI Roles

In real GenAI systems, FastAPI often sits between clients and AI services. It is commonly used for:

- Chat backends and prompt APIs
- LLM gateway services
- Embedding and retrieval pipelines
- RAG orchestration layers
- File ingestion and document processing
- Internal AI tooling and model-serving wrappers
- Authenticated APIs for AI products

If you want to work on AI products, learning FastAPI is a practical way to build the backend layer that makes models usable.

## 15-Day Roadmap

| Day | Topic | GenAI Angle |
| --- | --- | --- |
| 01 | FastAPI introduction and first app | Why FastAPI is the serving layer for AI systems |
| 02 | Routing, path params, query params | Model selection and prompt filtering endpoints |
| 03 | Pydantic and validation | Safe prompt and generation request contracts |
| 04 | CRUD and response models | Managing prompt templates and knowledge records |
| 05 | Dependency injection and config | Building reusable AI gateway components |
| 06 | Async programming and external clients | Concurrent LLM and embedding requests |
| 07 | JWT authentication | Protecting paid or internal AI endpoints |
| 08 | Middleware, logging, error handling | Observability for expensive AI calls |
| 09 | Background tasks and file uploads | Document ingestion pipelines |
| 10 | WebSockets and streaming | Real-time chat and token streaming |
| 11 | Caching and rate limiting | Cost control and reliability for AI APIs |
| 12 | Embeddings and vector search | Semantic search foundations |
| 13 | RAG document Q&A | Retrieval-augmented generation APIs |
| 14 | Docker, CI/CD, deployment, env config | Productionizing AI services |
| 15 | Capstone GenAI application | Portfolio-ready FastAPI + GenAI project |

## Repository Structure

```text
fastapi-genai-mastery/
├── README.md
├── requirements.txt
├── CAREER-TOOLKIT.md
├── Day-01-Introduction/
├── Day-02-Routing-Requests/
├── Day-03-Pydantic-Validation/
├── Day-04-CRUD-Response-Models/
├── Day-05-Dependencies-Config/
├── Day-06-Async-AI-Clients/
├── Day-07-Auth-JWT/
├── Day-08-Middleware-Errors-Logging/
├── Day-09-Background-Tasks-Uploads/
├── Day-10-WebSockets-Streaming/
├── Day-11-Caching-Rate-Limits/
├── Day-12-Embeddings-Vector-Search/
├── Day-13-RAG-Document-QA/
├── Day-14-Production-Docker-Deployment/
└── Day-15-Capstone-GenAI-App/
```

Every day contains:

- `README.md` for concepts and notes
- Runnable Python code
- `assignment.md` or `project-details.md`

## Suggested Daily Workflow

1. Read the `README.md`
2. Run the code locally
3. Open `/docs` and test endpoints
4. Complete the assignment
5. Write down what changed from a simple API to a GenAI-ready API

## Final Outcome Skills

After completing all 15 days, you should be able to:

- Design and ship FastAPI services confidently
- Wrap LLM providers behind clean APIs
- Build chat, prompt, and retrieval backends
- Add auth, caching, middleware, and error handling
- Create deployment-ready backend services for AI products
- Discuss FastAPI architecture in interviews with real examples

## Portfolio Tips

- Push your completed versions to GitHub
- Add screenshots of Swagger UI and sample requests
- Record short demos of streaming, uploads, and RAG search
- Mention the capstone in your resume and LinkedIn projects section

## Extra Resources In This Repo

- [CAREER-TOOLKIT.md](/Users/garvitanand/Desktop/Cowork/Github/learn-fastAPI/CAREER-TOOLKIT.md)
- [Day-15 Capstone](/Users/garvitanand/Desktop/Cowork/Github/learn-fastAPI/Day-15-Capstone-GenAI-App/README.md)

