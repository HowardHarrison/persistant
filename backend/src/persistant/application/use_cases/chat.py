"""Chat use case: authenticated multi-turn completion via the caller's AI key."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from persistant.application.resolve_user import resolve_user_id
from persistant.application.use_cases.ai_credentials import GetDecryptedAiApiKeyUseCase
from persistant.domain.exceptions import AiKeyRequiredError, NotFoundError, ValidationAppError
from persistant.domain.ports.llm_port import LlmPort
from persistant.domain.ports.session_repository_port import SessionRepositoryPort
from persistant.domain.ports.user_repository_port import UserRepositoryPort

MAX_MESSAGE_LENGTH = 4000
MAX_HISTORY_TURNS = 40

LlmFactory = Callable[[str], LlmPort]


@dataclass(frozen=True, slots=True)
class ChatHistoryTurn:
    """One prior chat turn supplied by the client.

    Attributes:
        role: ``user`` or ``assistant``.
        content: Turn text (already trimmed at the HTTP boundary).
    """

    role: str
    content: str


@dataclass(frozen=True, slots=True)
class ChatRequest:
    """Inbound chat request for the application layer.

    Attributes:
        access_token: Bearer session token.
        message: New user message text.
        history: Optional prior turns for multi-turn context (not persisted).
    """

    access_token: str
    message: str
    history: Sequence[ChatHistoryTurn] = ()


@dataclass(frozen=True, slots=True)
class ChatResponse:
    """Outbound chat response from the application layer.

    Attributes:
        reply: Model-generated reply text.
    """

    reply: str


class ChatUseCase:
    """Orchestrate chat completion using the caller's stored AI API key.

    Args:
        users: User repository.
        sessions: Session repository.
        decrypt_key: Use case that returns plaintext API keys in-process only.
        llm_factory: Builds an ``LlmPort`` from a decrypted API key.
    """

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        decrypt_key: GetDecryptedAiApiKeyUseCase,
        llm_factory: LlmFactory,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._decrypt_key = decrypt_key
        self._llm_factory = llm_factory

    async def execute(self, request: ChatRequest) -> ChatResponse:
        """Resolve the user, load their AI key, and complete the chat.

        Args:
            request: Authenticated chat input with optional history.

        Returns:
            ChatResponse: Model reply for the interface layer.

        Raises:
            UnauthenticatedError: Invalid or missing session.
            AiKeyRequiredError: No AI credential configured.
            ValidationAppError: Message/history fails business rules.
            LlmError: Provider failure.
        """
        message = request.message.strip()
        if not message:
            raise ValidationAppError("message is required.")
        if len(message) > MAX_MESSAGE_LENGTH:
            raise ValidationAppError(
                f"message must be at most {MAX_MESSAGE_LENGTH} characters."
            )

        history = list(request.history)
        if len(history) > MAX_HISTORY_TURNS:
            raise ValidationAppError(
                f"history must contain at most {MAX_HISTORY_TURNS} turns."
            )

        user_id = await resolve_user_id(
            request.access_token,
            users=self._users,
            sessions=self._sessions,
        )

        try:
            api_key = await self._decrypt_key.execute(user_id)
        except NotFoundError as exc:
            raise AiKeyRequiredError(
                "Configure an AI API key in Settings before chatting."
            ) from exc

        messages: list[tuple[str, str]] = []
        for turn in history:
            role = turn.role.strip().lower()
            content = turn.content.strip()
            if role not in {"user", "assistant"}:
                raise ValidationAppError("history role must be user or assistant.")
            if not content:
                raise ValidationAppError("history content is required.")
            if len(content) > MAX_MESSAGE_LENGTH:
                raise ValidationAppError(
                    f"history content must be at most {MAX_MESSAGE_LENGTH} characters."
                )
            messages.append((role, content))
        messages.append(("user", message))

        llm = self._llm_factory(api_key)
        reply = await llm.complete_chat(messages)
        return ChatResponse(reply=reply)
