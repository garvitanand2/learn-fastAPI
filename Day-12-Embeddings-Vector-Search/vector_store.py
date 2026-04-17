import hashlib
import math
from dataclasses import dataclass, field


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

