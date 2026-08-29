"""Chat HTTP endpoint tests (fake LLM; no real OpenAI calls)."""

from collections.abc import Sequence

import pytest
from fastapi.testclient import TestClient

from persistant.config import Settings
from persistant.domain.ports.llm_port import LlmPort
from persistant.main import create_app


class _FakeLlm:
    """LLM double that echoes the last user message."""

    async def complete(self, prompt: str) -> str:
        return f"reply:{prompt}"

    async def complete_chat(self, messages: Sequence[tuple[str, str]]) -> str:
        last_user = next(
            (content for role, content in reversed(messages) if role == "user"),
            "",
        )
        return f"reply:{last_user}"


def _fake_llm_factory(_api_key: str) -> LlmPort:
    return _FakeLlm()


@pytest.fixture
def chat_client(settings: Settings) -> TestClient:
    """Test client with a fake LLM factory (no OpenAI)."""
    app = create_app(settings=settings, llm_factory=_fake_llm_factory)
    with TestClient(app) as test_client:
        yield test_client


def _signup(client: TestClient, email: str = "chat-user@example.com") -> str:
    """Create a user and return the access token."""
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "email": email,
            "password": "securepass1",
            "display_name": "Chat User",
        },
    )
    assert response.status_code == 201
    return response.json()["access_token"]


def _save_ai_key(client: TestClient, token: str) -> None:
    """Persist a dummy OpenAI key for the caller."""
    response = client.put(
        "/api/v1/settings/ai-credential",
        headers={"Authorization": f"Bearer {token}"},
        json={"provider": "openai", "api_key": "sk-test-secret-key-1234"},
    )
    assert response.status_code == 204


def test_chat_requires_auth(chat_client: TestClient) -> None:
    """Unauthenticated chat should return 401 UNAUTHENTICATED."""
    response = chat_client.post(
        "/api/v1/chat/messages",
        json={"message": "hello"},
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHENTICATED"


def test_chat_requires_ai_key(chat_client: TestClient) -> None:
    """Authenticated user without AI key should get 403 AI_KEY_REQUIRED."""
    token = _signup(chat_client)
    response = chat_client.post(
        "/api/v1/chat/messages",
        headers={"Authorization": f"Bearer {token}"},
        json={"message": "hello"},
    )
    assert response.status_code == 403
    body = response.json()
    assert body["error"]["code"] == "AI_KEY_REQUIRED"
    assert "sk-test" not in str(body).lower()


def test_chat_success_with_fake_llm(chat_client: TestClient) -> None:
    """With a saved key and fake LLM, chat returns 200 reply."""
    token = _signup(chat_client)
    _save_ai_key(chat_client, token)
    response = chat_client.post(
        "/api/v1/chat/messages",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "message": "What should I study?",
            "history": [
                {"role": "user", "content": "hi"},
                {"role": "assistant", "content": "hello"},
            ],
        },
    )
    assert response.status_code == 200
    assert response.json() == {"reply": "reply:What should I study?"}
    assert "sk-test" not in response.text


def test_chat_empty_message_validation(chat_client: TestClient) -> None:
    """Empty message should return 422 VALIDATION_ERROR."""
    token = _signup(chat_client)
    _save_ai_key(chat_client, token)
    response = chat_client.post(
        "/api/v1/chat/messages",
        headers={"Authorization": f"Bearer {token}"},
        json={"message": "   "},
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
