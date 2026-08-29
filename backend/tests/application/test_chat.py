"""ChatUseCase unit tests with a fake LLM port."""

from collections.abc import Sequence
from uuid import uuid4

import pytest

from persistant.application.use_cases.ai_credentials import GetDecryptedAiApiKeyUseCase
from persistant.application.use_cases.chat import (
    ChatHistoryTurn,
    ChatRequest,
    ChatUseCase,
)
from persistant.domain.exceptions import AiKeyRequiredError, NotFoundError
from persistant.domain.entities.session import Session
from persistant.domain.entities.user import User
from persistant.infrastructure.persistence.memory_session_repository import (
    InMemorySessionRepository,
)
from persistant.infrastructure.persistence.memory_user_repository import (
    InMemoryUserRepository,
)
from persistant.application.auth_helpers import hash_token


class _FakeLlm:
    """Minimal LLM double for use-case tests."""

    def __init__(self) -> None:
        self.last_messages: Sequence[tuple[str, str]] | None = None

    async def complete(self, prompt: str) -> str:
        return f"echo:{prompt}"

    async def complete_chat(self, messages: Sequence[tuple[str, str]]) -> str:
        self.last_messages = messages
        last = messages[-1][1] if messages else ""
        return f"echo:{last}"


class _FakeDecrypt:
    """Decrypt double that returns a fixed key or raises NotFoundError."""

    def __init__(self, key: str | None) -> None:
        self._key = key

    async def execute(self, user_id):  # noqa: ANN001
        if self._key is None:
            raise NotFoundError("AI API key is not configured.")
        return self._key


async def _seed_user_session() -> tuple[InMemoryUserRepository, InMemorySessionRepository, str]:
    """Create an in-memory user + session and return repos plus raw token."""
    users = InMemoryUserRepository()
    sessions = InMemorySessionRepository()
    user = User(
        id=uuid4(),
        email="chat@example.com",
        password_hash="hash",
        display_name="Chat User",
    )
    await users.add(user)
    token = "test-access-token"
    from datetime import UTC, datetime, timedelta

    session = Session(
        id=uuid4(),
        user_id=user.id,
        token_hash=hash_token(token),
        expires_at=datetime.now(UTC) + timedelta(hours=1),
    )
    await sessions.add(session)
    return users, sessions, token


@pytest.mark.asyncio
async def test_chat_use_case_delegates_to_llm() -> None:
    """Chat use case should return the LLM reply for message + history."""
    users, sessions, token = await _seed_user_session()
    fake = _FakeLlm()

    use_case = ChatUseCase(
        users=users,
        sessions=sessions,
        decrypt_key=_FakeDecrypt("sk-test"),  # type: ignore[arg-type]
        llm_factory=lambda _key: fake,
    )
    response = await use_case.execute(
        ChatRequest(
            access_token=token,
            message="hello",
            history=[ChatHistoryTurn(role="user", content="hi"), ChatHistoryTurn(role="assistant", content="hey")],
        )
    )
    assert response.reply == "echo:hello"
    assert fake.last_messages == [
        ("user", "hi"),
        ("assistant", "hey"),
        ("user", "hello"),
    ]


@pytest.mark.asyncio
async def test_chat_use_case_requires_ai_key() -> None:
    """Missing AI credential should raise AiKeyRequiredError (not NotFound)."""
    users, sessions, token = await _seed_user_session()
    use_case = ChatUseCase(
        users=users,
        sessions=sessions,
        decrypt_key=_FakeDecrypt(None),  # type: ignore[arg-type]
        llm_factory=lambda _key: _FakeLlm(),
    )
    with pytest.raises(AiKeyRequiredError) as exc_info:
        await use_case.execute(ChatRequest(access_token=token, message="hello"))
    assert exc_info.value.code == "AI_KEY_REQUIRED"
    assert exc_info.value.status_code == 403
