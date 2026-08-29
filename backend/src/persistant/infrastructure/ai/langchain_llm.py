"""LangChain OpenAI chat model adapter behind ``LlmPort``."""

from collections.abc import Sequence

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from persistant.config import Settings
from persistant.domain.exceptions import LlmError
from persistant.domain.ports.llm_port import AbstractLlmPort

_SYSTEM_PROMPT = (
    "You are Persistant, a concise study and self-improvement assistant. "
    "Help the user learn, plan, and stay consistent. "
    "Do not call tools or browse the web. "
    "Keep answers clear and actionable."
)


class LangChainLlmAdapter(AbstractLlmPort):
    """Wrap ``ChatOpenAI`` using a per-user decrypted API key.

    Args:
        settings: Application settings containing model/provider config.
        api_key: Decrypted per-user OpenAI API key (required for calls).
    """

    def __init__(self, settings: Settings, api_key: str | None = None) -> None:
        self._settings = settings
        self._api_key = api_key

    def _build_client(self) -> ChatOpenAI:
        """Construct a ChatOpenAI client with the caller's key."""
        if not self._api_key:
            raise LlmError("AI API key is not available for this request.")
        return ChatOpenAI(
            api_key=self._api_key,
            model=self._settings.llm_model,
        )

    @staticmethod
    def _to_lc_messages(
        messages: Sequence[tuple[str, str]],
    ) -> list[SystemMessage | HumanMessage | AIMessage]:
        """Map role/content tuples to LangChain message objects."""
        converted: list[SystemMessage | HumanMessage | AIMessage] = []
        for role, content in messages:
            normalized = role.strip().lower()
            if normalized == "system":
                converted.append(SystemMessage(content=content))
            elif normalized == "assistant":
                converted.append(AIMessage(content=content))
            else:
                converted.append(HumanMessage(content=content))
        return converted

    @staticmethod
    def _extract_text(content: object) -> str:
        """Normalize LangChain message content to a plain string."""
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            parts: list[str] = []
            for block in content:
                if isinstance(block, str):
                    parts.append(block)
                elif isinstance(block, dict) and block.get("type") == "text":
                    text = block.get("text")
                    if isinstance(text, str):
                        parts.append(text)
            return "".join(parts)
        return str(content)

    async def complete(self, prompt: str) -> str:
        """Generate a completion for a single user prompt.

        Args:
            prompt: User prompt text.

        Returns:
            Model-generated response text.

        Raises:
            LlmError: When the provider call fails.
        """
        return await self.complete_chat([("user", prompt)])

    async def complete_chat(self, messages: Sequence[tuple[str, str]]) -> str:
        """Generate a reply for a multi-turn chat transcript.

        Prepends the Persistant system prompt unless ``messages`` already
        starts with a system turn.

        Args:
            messages: Ordered ``(role, content)`` pairs.

        Returns:
            Model-generated assistant reply text.

        Raises:
            LlmError: When the provider call fails. Never includes API keys.
        """
        transcript: list[tuple[str, str]] = list(messages)
        if not transcript or transcript[0][0].strip().lower() != "system":
            transcript = [("system", _SYSTEM_PROMPT), *transcript]

        client = self._build_client()
        try:
            result = await client.ainvoke(self._to_lc_messages(transcript))
        except LlmError:
            raise
        except Exception as exc:  # noqa: BLE001 — map any provider failure
            raise LlmError("The AI provider failed to generate a reply.") from exc

        text = self._extract_text(getattr(result, "content", result)).strip()
        if not text:
            raise LlmError("The AI provider returned an empty reply.")
        return text
