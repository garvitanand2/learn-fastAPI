from app.data.knowledge_base import KnowledgeBase
from app.services.llm_service import LLMService


class RAGService:
    def __init__(self, knowledge_base: KnowledgeBase, llm_service: LLMService) -> None:
        self.knowledge_base = knowledge_base
        self.llm_service = llm_service

    async def answer(self, question: str, top_k: int = 3) -> dict[str, object]:
        matches = self.knowledge_base.search(query=question, top_k=top_k)
        context = "\n".join(
            f"[{match['title']} | {match['source']}] {match['content']}" for match in matches
        )
        generation = await self.llm_service.answer_with_context(question=question, context=context)
        citations = [
            {
                "id": match["id"],
                "title": match["title"],
                "source": match["source"],
                "score": match["score"],
            }
            for match in matches
        ]
        return {
            "answer": generation["answer"],
            "model": generation["model"],
            "citations": citations,
        }

