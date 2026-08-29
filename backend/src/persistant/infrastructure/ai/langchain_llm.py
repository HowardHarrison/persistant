"""LangChain-backed LLM adapter stub.

Replace ``NotImplementedError`` paths with concrete LangChain chat models
when a per-user (or env) API key and provider packages are configured.
"""

from persistant.config import Settings
from persistant.domain.ports.llm_port import AbstractLlmPort


class LangChainLlmAdapter(AbstractLlmPort):
    """Adapter that will wrap LangChain chat models behind ``LlmPort``.

    Args:
        settings: Application settings containing model/provider config.
        api_key: Optional decrypted per-user API key from settings storage.
    """

    def __init__(self, settings: Settings, api_key: str | None = None) -> None:
        self._settings = settings
        self._api_key = api_key

    async def complete(self, prompt: str) -> str:
        """Generate a completion via LangChain.

        Args:
            prompt: User or system prompt text.

        Returns:
            Model-generated response text.

        Raises:
            NotImplementedError: Until a concrete LangChain model is wired.
        """
        has_key = bool(self._api_key)
        raise NotImplementedError(
            "LangChain LLM adapter is not configured yet. "
            f"Planned provider={self._settings.llm_provider!r} "
            f"model={self._settings.llm_model!r} "
            f"user_api_key_configured={has_key}."
        )
