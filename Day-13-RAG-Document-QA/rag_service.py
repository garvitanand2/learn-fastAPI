import hashlib
import math
import os

import httpx


def embed_text(text: str, dimensions: int = 16) -> list[float]:
    digest = hashlib.sha256(text.encode()).digest()
    return [digest[index] / 255 for index in range(dimensions)]


def cosine_similarity(left: list[float], right: list[float]) -> float:
    numerator = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return numerator / (left_norm * right_norm)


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

    def list_documents(self) -> list[dict[str, object]]:
        return self.documents

    def retrieve(self, question: str, top_k: int = 3) -> list[dict[str, object]]:
        query_vector = embed_text(question)
        ranked = []
        for document in self.documents:
            score = cosine_similarity(query_vector, document["vector"])
            ranked.append({**document, "score": round(score, 4)})
        return sorted(ranked, key=lambda item: item["score"], reverse=True)[:top_k]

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

