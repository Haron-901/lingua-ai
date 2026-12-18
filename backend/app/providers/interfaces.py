"""Provider contracts used throughout the backend."""

from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Any


class CredentialStore(ABC):
    """Read provider credentials."""

    @abstractmethod
    def get(self, provider_name: str) -> str | None:
        """Return a credential for a provider, or None."""


class LLMProvider(ABC):
    """Generate text from chat messages."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the provider name."""

    @abstractmethod
    async def complete(
        self,
        messages: list[dict[str, str]],
        model: str,
        *,
        temperature: float = 0.2,
        max_tokens: int = 1200,
    ) -> str:
        """Return a provider response."""

    @abstractmethod
    async def test_connection(self, model: str) -> tuple[bool, float, str]:
        """Test the provider with one tiny request."""


class STTProvider(ABC):
    """Transcribe recorded audio."""

    @abstractmethod
    async def transcribe(
        self,
        audio: bytes,
        *,
        language_hint: str,
    ) -> str:
        """Transcribe audio bytes."""


class TTSProvider(ABC):
    """Convert text to audio."""

    @abstractmethod
    async def synthesize(self, text: str, *, language: str, slow: bool = False) -> bytes:
        """Return synthesized audio bytes."""


class PronunciationProvider(ABC):
    """Score pronunciation."""

    @abstractmethod
    async def score(
        self,
        audio: bytes,
        *,
        reference_text: str,
        language: str,
    ) -> Mapping[str, Any]:
        """Return pronunciation scores."""
