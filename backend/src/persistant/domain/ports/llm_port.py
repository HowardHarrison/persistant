"""Port for large language model completions."""

from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import Protocol


class LlmPort(Protocol):
    """Contract for chat/completion providers (e.g. LangChain adapters)."""

    async def complete(self, prompt: str) -> str:
        """Generate a completion for a single prompt.

        Args:
            prompt: User or system prompt text.

        Returns:
            Model-generated response text.
        """
        ...

    async def complete_chat(self, messages: Sequence[tuple[str, str]]) -> str:
        """Generate a reply for a multi-turn chat transcript.

        Args:
            messages: Ordered ``(role, content)`` pairs. Roles are typically
                ``system``, ``user``, or ``assistant``.

        Returns:
            Model-generated assistant reply text.
        """
        ...


class AbstractLlmPort(ABC):
    """Abstract base alternative for explicit subclass adapters."""

    @abstractmethod
    async def complete(self, prompt: str) -> str:
        """Generate a completion for a single prompt.

        Args:
            prompt: User or system prompt text.

        Returns:
            Model-generated response text.
        """

    @abstractmethod
    async def complete_chat(self, messages: Sequence[tuple[str, str]]) -> str:
        """Generate a reply for a multi-turn chat transcript.

        Args:
            messages: Ordered ``(role, content)`` pairs.

        Returns:
            Model-generated assistant reply text.
        """
