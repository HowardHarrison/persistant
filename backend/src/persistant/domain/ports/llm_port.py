"""Port for large language model completions."""

from abc import ABC, abstractmethod
from typing import Protocol


class LlmPort(Protocol):
    """Contract for chat/completion providers (e.g. LangChain adapters)."""

    async def complete(self, prompt: str) -> str:
        """Generate a completion for the given prompt.

        Args:
            prompt: User or system prompt text.

        Returns:
            Model-generated response text.
        """
        ...


class AbstractLlmPort(ABC):
    """Abstract base alternative for explicit subclass adapters."""

    @abstractmethod
    async def complete(self, prompt: str) -> str:
        """Generate a completion for the given prompt.

        Args:
            prompt: User or system prompt text.

        Returns:
            Model-generated response text.
        """
