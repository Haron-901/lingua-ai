"""Mock providers for tests and offline development."""

import json

from app.providers.interfaces import LLMProvider


class MockLLMProvider(LLMProvider):
    """Return deterministic JSON-compatible responses."""

    def __init__(self, name: str = "mock") -> None:
        self._name = name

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
        del model, temperature, max_tokens
        prompt = messages[-1]["content"] if messages else ""
        return json.dumps(
            {
                "status": "mock",
                "message": "Offline provider response",
                "prompt": prompt[:200],
            }
        )

    async def test_connection(self, model: str) -> tuple[bool, float, str]:
        del model
        return True, 0.001, ""
