"""LangChain-backed LLM adapter stub.

Replace ``NotImplementedError`` paths with concrete LangChain chat models
when API keys and provider packages are configured.
"""

from persistant.config import Settings
from persistant.domain.ports.llm_port import AbstractLlmPort


class LangChainLlmAdapter(AbstractLlmPort):
    """Adapter that will wrap LangChain chat models behind ``LlmPort``.

    Args:
        settings: Application settings containing model/provider config.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def complete(self, prompt: str) -> str:
        """Generate a completion via LangChain.

        Args:
            prompt: User or system prompt text.

        Returns:
            Model-generated response text.

        Raises:
            NotImplementedError: Until a concrete LangChain model is wired.
        """
        raise NotImplementedError(
            "LangChain LLM adapter is not configured yet. "
            f"Planned provider={self._settings.llm_provider!r} "
            f"model={self._settings.llm_model!r}."
        )
