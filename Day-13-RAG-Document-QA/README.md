# Day 13: RAG Document Q&A

## What You Will Learn

- How a Retrieval-Augmented Generation (RAG) pipeline works end-to-end
- How to retrieve relevant context before answering
- How to design a grounded question-answering API
- How to connect FastAPI to an optional LLM provider with graceful fallback

## Concepts

- Retrieval phase (vector search for context)
- Prompt assembly and context injection
- Answer generation with grounding
- Source citations for transparency
- Fallback behavior when external LLM access is unavailable

## Why This Matters In GenAI

RAG is one of the most practical GenAI application patterns. Instead of asking a model to answer from memory, you retrieve relevant documents and generate an answer grounded in that context. This reduces hallucinations and keeps responses factual.

## Code Walkthrough

### `rag_service.py` — RAG Service

```python
class RAGService:
    def __init__(self) -> None:
        self.documents: list[dict[str, object]] = []
        self.next_id = 1
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    def add_document(self, text: str, source: str) -> dict[str, object]:
        document = {
            "id": self.next_id,
            "text": text,
            "source": source,
            "vector": embed_text(text),
        }
        self.documents.append(document)
        self.next_id += 1
        return document

    def retrieve(self, question: str, top_k: int = 3) -> list[dict[str, object]]:
        query_vector = embed_text(question)
        ranked = []
        for document in self.documents:
            score = cosine_similarity(query_vector, document["vector"])
            ranked.append({**document, "score": round(score, 4)})
        return sorted(ranked, key=lambda item: item["score"], reverse=True)[:top_k]
```

The service embeds documents and stores them. When you ask a question, it retrieves top-k similar documents.

```python
    async def answer(self, question: str, top_k: int = 3) -> dict[str, object]:
        matches = self.retrieve(question=question, top_k=top_k)
        context = "\n".join(f"[{match['source']}] {match['text']}" for match in matches)
        answer = await self._generate_answer(question=question, context=context)
        citations = [{"id": match["id"], "source": match["source"], "score": match["score"]} for match in matches]
        return {"answer": answer, "citations": citations}

    async def _generate_answer(self, question: str, context: str) -> str:
        if not self.api_key:
            return (
                "Fallback answer based on retrieved context: "
                f"Question='{question}'. Relevant context='{context[:220]}'."
            )

        headers = {"Authorization": f"Bearer {self.api_key}"}
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "Answer only from the supplied context. Mention uncertainty if context is weak.",
                },
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
            ],
            "temperature": 0.1,
        }

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    headers=headers,
                )
                response.raise_for_status()
        except httpx.HTTPError:
            return (
                "Provider call failed, so the service returned a grounded fallback answer "
                f"from context: {context[:220]}"
            )

        body = response.json()
        return body["choices"][0]["message"]["content"]
```

The full RAG pipeline:
1. **Retrieve** — get top-k documents
2. **Assemble** — format them as context
3. **Generate** — call an LLM with system prompt + context + question
4. **Cite** — include source information so users know where the answer came from
5. **Fallback** — if no API key or provider fails, return a grounded answer from the context alone

---

## API Endpoints

### `GET /documents`

**What it does:** Lists all documents in the knowledge base.

**Response:**
```json
{
  "documents": [
    {
      "id": 1,
      "text": "FastAPI is a strong choice for LLM gateways...",
      "source": "architecture-notes"
    },
    {
      "id": 2,
      "text": "Embeddings let us compare the semantic meaning...",
      "source": "rag-guide"
    }
  ]
}
```

---

### `POST /documents`

**What it does:** Adds a new document to the knowledge base.

**Request body:**
```json
{
  "text": "Vector databases enable fast similarity search at scale.",
  "source": "vector-db-guide"
}
```

**Response (201):**
```json
{
  "id": 4,
  "text": "Vector databases enable fast similarity search at scale.",
  "source": "vector-db-guide"
}
```

---

### `POST /ask`

**What it does:** Asks a question. The service retrieves relevant documents, sends them as context to an LLM, and returns a grounded answer with citations.

**Request body:**
```json
{
  "question": "Why should I use FastAPI for AI?",
  "top_k": 3
}
```

**Response (with OPENAI_API_KEY set):**
```json
{
  "question": "Why should I use FastAPI for AI?",
  "answer": "FastAPI is well-suited for AI applications because it supports async I/O for handling external API calls efficiently, provides automatic validation via Pydantic, and generates interactive API docs automatically.",
  "citations": [
    {
      "id": 1,
      "source": "architecture-notes",
      "score": 0.8234
    }
  ]
}
```

**Response (fallback, no API key):**
```json
{
  "question": "Why should I use FastAPI for AI?",
  "answer": "Fallback answer based on retrieved context: Question='Why should I use FastAPI for AI?'. Relevant context='FastAPI is a strong choice for LLM gateways because...'",
  "citations": [
    {
      "id": 1,
      "source": "architecture-notes",
      "score": 0.8234
    }
  ]
}
```

---

## Run It

```bash
cd Day-13-RAG-Document-QA
uvicorn main:app --reload
```

If `OPENAI_API_KEY` is not set, the example uses a grounded local fallback so you can still understand the architecture.

## Testing

1. **List documents:**
   ```bash
   curl http://localhost:8000/documents
   ```

2. **Ask a question:**
   ```bash
   curl -X POST http://localhost:8000/ask \
     -H "Content-Type: application/json" \
     -d '{"question":"What is RAG?","top_k":2}'
   ```

3. **Add a document and re-ask:**
   ```bash
   curl -X POST http://localhost:8000/documents \
     -H "Content-Type: application/json" \
     -d '{"text":"Vector search uses embeddings to find semantically similar documents.","source":"embedding-guide"}'

   # Then ask a related question and see if the new document is cited
   ```

## Bonus

Add metadata-based filtering so users can search only one collection, team, or document type.
