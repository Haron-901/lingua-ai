"""Credential stores."""

import os

from app.providers.interfaces import CredentialStore


class EnvCredentialStore(CredentialStore):
    """Read provider credentials from environment variables."""

    def get(self, provider_name: str) -> str | None:
        """Return an environment-backed credential."""

        environment_names = {
            "groq": "GROQ_API_KEY",
            "gemini": "GEMINI_API_KEY",
            "openrouter": "OPENROUTER_API_KEY",
            "nvidia_nim": "NVIDIA_NIM_API_KEY",
            "cloudflare": "CLOUDFLARE_API_TOKEN",
        }
        key = environment_names.get(provider_name)
        if key is None:
            return None
        value = os.getenv(key)
        return value.strip() if value and value.strip() else None
