# Day 04: CRUD And Response Models

## What You Will Learn

- How to build full CRUD endpoints in FastAPI
- How to use separate models for create, update, and response payloads
- How to raise `HTTPException` with correct status codes
- How CRUD patterns map to real AI product backends

## Concepts

- `POST`, `GET`, `PATCH`, and `DELETE` verbs
- Separate input (`DocumentCreate`) and output (`DocumentPublic`) models
- Partial update with `model_copy` and `exclude_none`
- `HTTPException` for 404 errors
- In-memory dict as a fake database
- Response model field shaping (`content_preview` hides the full content)

## Why This Matters In GenAI

Many AI systems store reusable prompt templates, evaluation datasets, agent definitions, and knowledge documents. CRUD endpoints are the foundation for managing those assets safely.

## Code Walkthrough (`app.py`)

### Data Models

```python
class DocumentCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    content: str = Field(..., min_length=10)
    tag: Literal["policy", "faq", "prompt", "guide"]
```

`DocumentCreate` is the write model — it carries all fields the caller must supply. `tag` is constrained to four known values.

```python
class DocumentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=100)
    content: str | None = Field(default=None, min_length=10)
    tag: Literal["policy", "faq", "prompt", "guide"] | None = None
```

`DocumentUpdate` is the partial-update model — every field is optional (`None` by default). The `PATCH` handler calls `model_dump(exclude_none=True)` so only supplied fields are applied.

```python
class DocumentPublic(BaseModel):
    id: int
    title: str
    tag: str
    content_preview: str
```

`DocumentPublic` is the read model. It exposes `content_preview` (first 60 chars) instead of the full content, and it carries the auto-assigned `id`. This shields internal data from leaking through the API.

### In-Memory Store

```python
documents: dict[int, DocumentCreate] = {}
next_id = 1
```

A plain dict acts as the database for learning. `next_id` is a global counter that increments on every create.

---

## API Endpoints

### `POST /documents`

**What it does:** Creates a new document, assigns it an integer ID, stores it in memory, and returns a `DocumentPublic` response. Status code is `201 Created`.

**Request body:**
```json
{
  "title": "Customer Service FAQ",
  "content": "This document answers common questions about our product.",
  "tag": "faq"
}
```

**Response (201):**
```json
{
  "id": 1,
  "title": "Customer Service FAQ",
  "tag": "faq",
  "content_preview": "This document answers common questions about our product."
}
```

---

### `GET /documents`

**What it does:** Returns all stored documents as a list of `DocumentPublic`. Returns an empty list `[]` when the store is empty.

**Response:**
```json
[
  {
    "id": 1,
    "title": "Customer Service FAQ",
    "tag": "faq",
    "content_preview": "This document answers common questions about our product."
  }
]
```

---

### `GET /documents/{document_id}`

**What it does:** Retrieves the full `DocumentCreate` record (including the complete content) for a specific ID. Returns `404` if the ID does not exist.

**Response (200):**
```json
{
  "title": "Customer Service FAQ",
  "content": "This document answers common questions about our product.",
  "tag": "faq"
}
```

**Response (404):**
```json
{ "detail": "Document not found." }
```

---

### `PATCH /documents/{document_id}`

**What it does:** Partially updates a document. Only fields provided in the request body are changed; omitted fields keep their current values. Uses Pydantic's `model_copy(update=...)` with `exclude_none=True` to safely merge changes.

**Request body (partial update — only title):**
```json
{ "title": "Updated FAQ Title" }
```

**Response (200):**
```json
{
  "id": 1,
  "title": "Updated FAQ Title",
  "tag": "faq",
  "content_preview": "This document answers common questions about our product."
}
```

---

### `DELETE /documents/{document_id}`

**What it does:** Deletes a document from the store. Returns `204 No Content` on success. Returns `404` if the document does not exist.

**Response (204):** Empty body

**Response (404):**
```json
{ "detail": "Document not found." }
```

---

## Run It

```bash
cd Day-04-CRUD-Response-Models
uvicorn app:app --reload
```

## Bonus

Add a `search` query parameter to `GET /documents` that filters results by `title` substring or `tag` value.
