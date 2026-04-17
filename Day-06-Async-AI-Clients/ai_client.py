import os

import httpx


class LLMProviderClient:
    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.default_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    async def complete(self, prompt: str, model: str | None = None) -> dict[str, str]:
        chosen_model = model or self.default_model

        if not self.api_key:
            return self._mock_completion(prompt=prompt, model=chosen_model)

        payload = {
            "model": chosen_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
        }

        headers = {"Authorization": f"Bearer {self.api_key}"}

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    headers=headers,
                )
                response.raise_for_status()
        except httpx.HTTPError:
            # In a learning repo we degrade gracefully so the example still teaches structure.
            return self._mock_completion(prompt=prompt, model=chosen_model)

        body = response.json()
        content = body["choices"][0]["message"]["content"]
        return {"model": chosen_model, "output": content}

    def _mock_completion(self, prompt: str, model: str) -> dict[str, str]:
        return {
            "model": model,
            "output": f"Mock completion for prompt: {prompt[:120]}",
        }

