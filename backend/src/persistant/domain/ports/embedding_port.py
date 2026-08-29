"""Port for text embedding generation."""

from abc import ABC, abstractmethod
from typing import Protocol


class EmbeddingPort(Protocol):
    """Contract for embedding providers used by vector search."""

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """Embed a batch of texts.

        Args:
            texts: Input strings to embed.

        Returns:
            One embedding vector per input text.
        """
        ...


class AbstractEmbeddingPort(ABC):
    """Abstract base alternative for explicit subclass adapters."""

    @abstractmethod
    async def embed(self, texts: list[str]) -> list[list[float]]:
        """Embed a batch of texts.

        Args:
            texts: Input strings to embed.

        Returns:
            One embedding vector per input text.
        """
