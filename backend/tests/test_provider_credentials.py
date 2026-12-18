"""Credential store tests."""

from app.providers.credentials import EnvCredentialStore


def test_env_credential_store_reads_provider_key(monkeypatch) -> None:
    monkeypatch.setenv("GROQ_API_KEY", "  test-key  ")

    assert EnvCredentialStore().get("groq") == "test-key"


def test_env_credential_store_returns_none_for_missing_key(monkeypatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    assert EnvCredentialStore().get("gemini") is None
