"""ChatUseCase unit tests with a fake LLM port."""

import pytest

from persistant.application.use_cases.chat import ChatRequest, ChatUseCase


class _FakeLlm:
    """Minimal LLM double for use-case tests."""

    async def complete(self, prompt: str) -> str:
        return f"echo:{prompt}"


@pytest.mark.asyncio
async def test_chat_use_case_delegates_to_llm() -> None:
    """Chat use case should return the LLM reply unchanged."""
    use_case = ChatUseCase(llm=_FakeLlm())
    response = await use_case.execute(ChatRequest(message="hello"))
    assert response.reply == "echo:hello"
