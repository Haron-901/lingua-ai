"""Provider configuration and failover router."""

import os
import time
from pathlib import Path
from typing import Any

import httpx
import yaml

from app.providers.cloudflare import CloudflareProvider
from app.providers.credentials import EnvCredentialStore
from app.providers.interfaces import CredentialStore, LLMProvider
from app.providers.mock import MockLLMProvider
from app.providers.openai_compatible import OpenAICompatibleProvider


class ProviderRouter:
    """Route LLM requests with cooldown and failover."""

    def __init__(
        self,
        providers: dict[str, dict[str, Any]],
        task_models: dict[str, dict[str, str]],
        credential_store: CredentialStore,
        *,
        cooldown_seconds: int = 60,
    ) -> None:
        self.provider_configs = providers
        self.task_models = task_models
        self.credential_store = credential_store
        self.cooldown_seconds = cooldown_seconds
        self.cooldowns: dict[str, float] = {}
        self.failures: dict[str, int] = {}
        self.usage: dict[str, int] = {}
        self.providers: dict[str, LLMProvider] = {}
        self.mock = MockLLMProvider()
        self._load_providers()

    def _load_providers(self) -> None:
        self.providers = {}
        for name, config in sorted(
            self.provider_configs.items(),
            key=lambda item: item[1].get("priority", 100),
        ):
            if not config.get("enabled", True):
                continue
            credential = self.credential_store.get(name)
            if credential:
                if name == "cloudflare":
                    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
                    if account_id:
                        self.providers[name] = CloudflareProvider(credential, account_id)
                    continue
                base_url = str(config["base_url"])
                self.providers[name] = OpenAICompatibleProvider(name, credential, base_url)

    def status(self) -> dict[str, object]:
        """Return provider status without exposing credentials."""

        now = time.monotonic()
        results: list[dict[str, object]] = []
        for name, config in sorted(
            self.provider_configs.items(),
            key=lambda item: item[1].get("priority", 100),
        ):
            cooldown_until = self.cooldowns.get(name, 0)
            results.append(
                {
                    "name": name,
                    "enabled": bool(config.get("enabled", True)),
                    "configured": name in self.providers,
                    "priority": config.get("priority", 100),
                    "health": "cooldown" if cooldown_until > now else "available",
                    "cooldown_remaining_seconds": max(0, int(cooldown_until - now)),
                    "today_usage": self.usage.get(name, 0),
                    "daily_limit": config.get("daily_limit"),
                }
            )
        return {"providers": results}

    async def complete(
        self,
        messages: list[dict[str, str]],
        *,
        task: str = "fast",
        temperature: float = 0.2,
        max_tokens: int = 1200,
    ) -> tuple[str, str]:
        """Complete a request with automatic provider failover."""

        now = time.monotonic()
        task_map = self.task_models.get(task, self.task_models["fast"])
        ordered_names = sorted(
            self.providers,
            key=lambda name: self.provider_configs[name].get("priority", 100),
        )
        for name in ordered_names:
            if self.cooldowns.get(name, 0) > now:
                continue
            daily_limit = self.provider_configs[name].get("daily_limit")
            if daily_limit is not None and self.usage.get(name, 0) >= daily_limit:
                continue
            provider = self.providers[name]
            model = task_map.get(name)
            if not model:
                continue
            try:
                text = await provider.complete(
                    messages,
                    model,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                self.failures[name] = 0
                self.usage[name] = self.usage.get(name, 0) + 1
                return text, name
            except (httpx.TimeoutException, httpx.HTTPStatusError, httpx.RequestError) as error:
                status_code = getattr(error.response, "status_code", None)
                if status_code not in (429, *range(500, 600)) and not isinstance(
                    error,
                    httpx.TimeoutException,
                ):
                    continue
                failures = self.failures.get(name, 0) + 1
                self.failures[name] = failures
                delay = min(self.cooldown_seconds * (2 ** (failures - 1)), 3600)
                self.cooldowns[name] = time.monotonic() + delay

        text = await self.mock.complete(
            messages,
            "",
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return text, "mock"

    async def test_connection(self, name: str) -> tuple[bool, float, str]:
        """Test a configured provider or return a safe offline result."""

        provider = self.providers.get(name)
        if provider is None:
            return False, 0.0, "Provider is not configured"
        model = next(
            (models.get(name) for models in self.task_models.values() if models.get(name)),
            "",
        )
        if not model:
            return False, 0.0, "No model configured for provider"
        return await provider.test_connection(model)


def build_default_router() -> ProviderRouter:
    """Build a provider router from YAML defaults and environment credentials."""

    config_path = Path(__file__).resolve().parents[2] / "config" / "providers.yaml"
    with config_path.open("r", encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    return ProviderRouter(
        providers=config["providers"],
        task_models=config["task_models"],
        credential_store=EnvCredentialStore(),
    )
