"""Cloudflare Workers AI provider."""

import time

import httpx

from app.providers.interfaces import LLMProvider


class CloudflareProvider(LLMProvider):
    """Call a Cloudflare Workers AI text generation model."""

    def __init__(self, api_token: str, account_id: str) -> None:
        self._name = "cloudflare"
        self.api_token = api_token
        self.account_id = account_id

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
        del temperature
        url = f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run/{model}"
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                url,
                headers={"Authorization": f"Bearer {self.api_token}"},
                json={"messages": messages, "max_tokens": max_tokens},
            )
            response.raise_for_status()
            data = response.json()
        if not data.get("success"):
            raise httpx.HTTPError(data)
        return data["result"]["response"]

    async def test_connection(self, model: str) -> tuple[bool, float, str]:
        started = time.perf_counter()
        try:
            await self.complete(
                [{"role": "user", "content": "Reply with OK."}],
                model,
                max_tokens=1,
            )
        except Exception as error:
            return False, time.perf_counter() - started, str(error)
        return True, time.perf_counter() - started, ""
