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
- Pydantic response models
- Application metadata

## Why This Matters In GenAI

Most GenAI products do not expose raw model calls directly. They usually place a backend service in front of the model. FastAPI is a popular choice for that layer because it is quick to build, type-friendly, and easy to document for frontend teams and other backend services.

## Code Walkthrough (`main.py`)

### App Setup

```python
app = FastAPI(
    title="Day 01 - FastAPI Introduction",
    description="A minimal FastAPI app that acts like the first layer of a GenAI backend.",
    version="1.0.0",
)
```

`FastAPI()` creates the ASGI application. The `title`, `description`, and `version` fields are surfaced automatically in the `/docs` UI. This is your first point of contact with FastAPI's self-documenting behaviour.

### Pydantic Response Model

```python
class CourseStatus(BaseModel):
    course: str
    focus_area: str
    day: int
    ready: bool
```

`CourseStatus` is a Pydantic model used as a typed response shape. When you annotate a route with `response_model=CourseStatus`, FastAPI serialises and validates the output automatically.

### `LearnerProfile` Model (Assignment Solution)

```python
class LearnerProfile(BaseModel):
    name: str
    role_goal: str
    learning_deadline: str
```

This is the solution to the day's assignment: define a Pydantic model to describe a learner and return it from an endpoint. It demonstrates the same response-model pattern as `CourseStatus`.

---

## API Endpoints

### `GET /`

**What it does:** Returns a welcome message and a hint to open `/docs`.

**Response:**
```json
{
  "message": "Welcome to FastAPI GenAI Mastery.",
  "next_step": "Open /docs to inspect the generated API documentation."
}
```

---

### `GET /health`

**What it does:** A simple liveness check. Returns `{"status": "ok"}`. Every production AI service exposes a health endpoint for load balancers and monitoring.

**Response:**
```json
{ "status": "ok" }
```

---

### `GET /status`

**What it does:** Returns a structured `CourseStatus` object. Shows how to use `response_model` so FastAPI enforces the output shape and generates accurate schema docs.

**Response:**
```json
{
  "course": "FastAPI GenAI Mastery",
  "focus_area": "Backend foundations for AI applications",
  "day": 1,
  "ready": true
}
```

---

### `GET /profile`

**What it does:** Returns a `LearnerProfile` for the current learner. This is the assignment solution — it shows how to create a new endpoint backed by its own response model.

**Response:**
```json
{
  "name": "Garvit Anand",
  "role_goal": "Lead GenAI Engineer",
  "learning_deadline": "2024-12-31"
}
```

---

### `GET /skills`

**What it does:** Returns a list of skills being developed during this course. Shows how to return a plain dict with a list value — no Pydantic model required when the shape is simple.

**Response:**
```json
{
  "skills": ["GenAI Fundamentals", "FastAPI Development", ...]
}
```

---

### `GET /motivation`

**What it does:** Returns a motivational blurb about FastAPI. Shows a plain `dict[str, str]` response — the simplest possible return type.

---

## Files

- `main.py` — first FastAPI app with all six endpoints
- `assignment.md` — mini task for practice

## Run It

```bash
cd Day-01-Introduction
uvicorn main:app --reload
```

## Bonus

Explore `/docs` and notice how FastAPI generates an API contract without extra tooling. In GenAI teams, that reduces friction when multiple services need to call your API.
