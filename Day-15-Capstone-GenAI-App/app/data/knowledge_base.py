from dataclasses import dataclass, field

from app.services.embedding_service import EmbeddingService


@dataclass
class StoredKnowledge:
    id: int
    title: str
    content: str
    source: str
    vector: list[float] = field(default_factory=list)


class KnowledgeBase:
    def __init__(self, embedding_service: EmbeddingService) -> None:
        self.embedding_service = embedding_service
        self.documents: list[StoredKnowledge] = []
        self.next_id = 1

    def add_document(self, title: str, content: str, source: str) -> StoredKnowledge:
        document = StoredKnowledge(
            id=self.next_id,
            title=title,
            content=content,
            source=source,
            vector=self.embedding_service.embed(content),
        )
        self.documents.append(document)
        self.next_id += 1
        return document

    def list_documents(self) -> list[StoredKnowledge]:
        return self.documents

    def search(self, query: str, top_k: int = 3) -> list[dict[str, object]]:
        query_vector = self.embedding_service.embed(query)
        scored = []
        for document in self.documents:
            score = self.embedding_service.cosine_similarity(query_vector, document.vector)
            scored.append(
                {
                    "id": document.id,
                    "title": document.title,
                    "content": document.content,
                    "source": document.source,
                    "score": round(score, 4),
                }
            )
        return sorted(scored, key=lambda item: item["score"], reverse=True)[:top_k]

