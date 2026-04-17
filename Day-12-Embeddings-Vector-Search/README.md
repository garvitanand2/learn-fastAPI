# Day 12: Embeddings And Vector Search

## What You Will Learn

- How semantic search works at a conceptual level
- How embeddings turn text into vectors of numbers
- How vector similarity (cosine distance) powers retrieval
- How to prototype vector search before adopting FAISS or Pinecone

## Concepts

- Embedding generation (SHA256-based for learning)
- Cosine similarity calculation
- Top-k retrieval
- Vector stores and indexing
- Search versus exact keyword matching

## Why This Matters In GenAI

Embeddings and vector search are the backbone of semantic retrieval, recommendation, clustering, and RAG systems. This day gives you the logic before you plug in a managed vector database.

## Code Walkthrough

### `vector_store.py` — Vector Math

```python
def embed_text(text: str, dimensions: int = 16) -> list[float]:
    digest = hashlib.sha256(text.encode()).digest()
    return [digest[index] / 255 for index in range(dimensions)]
```

Converts text to a 16-dimensional vector. In production, you'd use a real embedding model (OpenAI, Cohere, etc.). Here, SHA256 provides deterministic fake embeddings for learning.

```python
def cosine_similarity(left: list[float], right: list[float]) -> float:
    numerator = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return numerator / (left_norm * right_norm)
```

Computes cosine similarity between two vectors. Values range from 0 (orthogonal) to 1 (identical direction).

### `SimpleVectorStore` — Storage and Search

```python
@dataclass
class StoredDocument:
    id: int
    text: str
    metadata: dict[str, str] = field(default_factory=dict)
    vector: list[float] = field(default_factory=list)

class SimpleVectorStore:
    def __init__(self) -> None:
        self.documents: list[StoredDocument] = []
        self.next_id = 1

    def add_document(self, text: str, metadata: dict[str, str] | None = None) -> StoredDocument:
        document = StoredDocument(
            id=self.next_id,
            text=text,
            metadata=metadata or {},
            vector=embed_text(text),
        )
        self.documents.append(document)
        self.next_id += 1
        return document

    def search(self, query: str, top_k: int = 3) -> list[dict[str, object]]:
        query_vector = embed_text(query)
        scored = [
            {
                "id": document.id,
                "text": document.text,
                "metadata": document.metadata,
                "score": round(cosine_similarity(query_vector, document.vector), 4),
            }
            for document in self.documents
        ]
        return sorted(scored, key=lambda item: item["score"], reverse=True)[:top_k]
```

- `add_document()` embeds the text and stores it with metadata
- `search()` computes cosine similarity between the query and all documents, then returns the top-k matches sorted by score

### `main.py` — Pre-populated Store

```python
vector_store.add_document("FastAPI is often used to build APIs for LLM-powered chat services.", {"source": "course"})
vector_store.add_document("Embeddings let us compare the semantic meaning of text, not just exact words.", {"source": "course"})
vector_store.add_document("RAG combines retrieval with generation to ground model responses in external knowledge.", {"source": "course"})
```

Three seed documents so the store is not empty when you first test.

---

## API Endpoints

### `POST /documents`

**What it does:** Adds a new document to the vector store and returns the stored record with its auto-assigned ID and vector representation.

**Request body:**
```json
{
  "text": "Vector databases store high-dimensional embeddings for fast retrieval.",
  "source": "manual"
}
```

**Response (201):**
```json
{
  "id": 4,
  "text": "Vector databases store high-dimensional embeddings for fast retrieval.",
  "metadata": {"source": "manual"}
}
```

---

### `GET /search`

**What it does:** Searches the vector store for documents semantically similar to the query. Returns the top-k results sorted by cosine similarity score.

**Query parameters:**
- `query` — the search text
- `top_k` — number of results to return, default `3`

**Example request:**
```
GET /search?query=fastapi+for+chatbots&top_k=2
```

**Response:**
```json
{
  "query": "fastapi for chatbots",
  "matches": [
    {
      "id": 1,
      "text": "FastAPI is often used to build APIs for LLM-powered chat services.",
      "metadata": {"source": "course"},
      "score": 0.8234
    },
    {
      "id": 3,
      "text": "RAG combines retrieval with generation to ground model responses in external knowledge.",
      "metadata": {"source": "course"},
      "score": 0.5123
    }
  ]
}
```

The top match is about FastAPI and chat, so it scores highest. The RAG match is less relevant but still appears in top-2.

---

## Run It

```bash
cd Day-12-Embeddings-Vector-Search
uvicorn main:app --reload
```

## Testing

1. **Add a new document:**
   ```bash
   curl -X POST http://localhost:8000/documents \
     -H "Content-Type: application/json" \
     -d '{"text":"Semantic search finds similar meaning without exact keyword matching.","source":"tutorial"}'
   ```

2. **Search for a query:**
   ```bash
   curl "http://localhost:8000/search?query=semantic+similarity&top_k=3"
   ```

3. **Observe the scores:**
   - Documents with high semantic overlap will have scores near 1.0
   - Unrelated documents will have scores near 0.0

## Production Note

The example uses a pure Python vector store so you can learn the flow locally. In real systems, you would often swap this for:
- **FAISS** (fast local search)
- **Pinecone** (serverless cloud)
- **Qdrant** (self-hosted)
- **Weaviate** (self-hosted)
- **pgvector** (PostgreSQL extension)

## Bonus

Attach metadata filters such as `source=blog` or `category=faq` and modify the search logic to pre-filter documents before scoring.
