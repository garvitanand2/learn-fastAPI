import httpx

from app.core.config import Settings


class LLMService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def answer_with_context(self, question: str, context: str) -> dict[str, str]:
        if not self.settings.openai_api_key:
            return {
                "model": f"{self.settings.default_model}-fallback",
                "answer": (
                    "Fallback answer generated from retrieved context. "
                    f"Question='{question}'. Context='{context[:250]}'."
                ),
            }

        payload = {
            "model": self.settings.default_model,
            "messages": [
                {
                    "role": "system",
                    "content": "Answer using only the provided context. Say when the context is insufficient.",
                },
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
            ],
            "temperature": 0.2,
        }
        headers = {"Authorization": f"Bearer {self.settings.openai_api_key}"}

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                response = await client.post(
                    f"{self.settings.openai_base_url}/chat/completions",
                    json=payload,
                    headers=headers,
                )
                response.raise_for_status()
        except httpx.HTTPError:
            return {
                "model": f"{self.settings.default_model}-fallback",
                "answer": (
                    "External LLM call failed, so the service returned a grounded fallback summary. "
                    f"Context='{context[:250]}'."
                ),
            }

        body = response.json()
        return {
            "model": self.settings.default_model,
            "answer": body["choices"][0]["message"]["content"],
        }

