"""Chat / RAG use-case stub wired for future LangChain integration."""

from dataclasses import dataclass

from persistant.domain.ports.llm_port import LlmPort


@dataclass(frozen=True, slots=True)
class ChatRequest:
    """Inbound chat request for the application layer.

    Attributes:
        message: User message text.
    """

    message: str


@dataclass(frozen=True, slots=True)
class ChatResponse:
    """Outbound chat response from the application layer.

    Attributes:
        reply: Model-generated reply text.
    """

    reply: str


class ChatUseCase:
    """Orchestrate a single-turn chat completion via an LLM port.

    This use case is intentionally thin so LangChain, retrieval, and tooling
    can be composed in infrastructure without leaking into the domain.

    Args:
        llm: LLM port implementation (LangChain adapter later).
    """

    def __init__(self, llm: LlmPort) -> None:
        self._llm = llm

    async def execute(self, request: ChatRequest) -> ChatResponse:
        """Run a chat completion for the given request.

        Args:
            request: User chat input.

        Returns:
            ChatResponse: Model reply wrapped for the interface layer.
        """
        reply = await self._llm.complete(request.message)
        return ChatResponse(reply=reply)
