"""OpenAI-compatible LLM providers."""

import time

import httpx

from app.providers.interfaces import LLMProvider


class OpenAICompatibleProvider(LLMProvider):
    """Call providers that implement the OpenAI chat completions API."""

    def __init__(self, name: str, api_key: str, base_url: str) -> None:
        self._name = name
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    @property
    def name(self) -> str:
        return self._name

    async def complete(
        self,
        messages: list[dict[str, str]],
        model: str,
        *,
        temperature: float = 0.2,
        max_tokens: int = 1200,
    ) -> str:
        headers = {"Authorization": f"Bearer {self.api_key}"}
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json={
                    "model": model,
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                },
            )
            response.raise_for_status()
            data = response.json()
        return data["choices"][0]["message"]["content"]

    async def test_connection(self, model: str) -> tuple[bool, float, str]:
        started = time.perf_counter()
        try:
            await self.complete(
                [{"role": "user", "content": "Reply with OK."}],
                model=model,
                max_tokens=1,
            )
        except Exception as error:
            return False, time.perf_counter() - started, str(error)
        return True, time.perf_counter() - started, ""
