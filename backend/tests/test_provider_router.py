"""Provider router tests."""

import pytest

from app.providers.interfaces import CredentialStore
from app.providers.router import ProviderRouter


class MissingCredentialStore(CredentialStore):
    def get(self, provider_name: str) -> str | None:
        del provider_name
        return None


@pytest.mark.asyncio
async def test_router_returns_mock_when_no_provider_is_configured() -> None:
    router = ProviderRouter(
        providers={
            "groq": {"enabled": True, "priority": 10, "daily_limit": 10},
        },
        task_models={"fast": {"groq": "test-model"}},
        credential_store=MissingCredentialStore(),
    )

    text, provider_name = await router.complete(
        [{"role": "user", "content": "Say hello"}],
    )

    assert provider_name == "mock"
    assert '"status": "mock"' in text


def test_status_redacts_provider_configuration() -> None:
    router = ProviderRouter(
        providers={
            "groq": {
                "enabled": True,
                "priority": 10,
                "base_url": "https://example.invalid",
                "daily_limit": 100,
            },
        },
        task_models={"fast": {"groq": "test-model"}},
        credential_store=MissingCredentialStore(),
    )

    status = router.status()

    assert status["providers"][0]["configured"] is False
    assert "base_url" not in status["providers"][0]
    assert "test-model" not in str(status)
