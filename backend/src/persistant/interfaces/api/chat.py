"""Chat HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends

from persistant.application.use_cases.chat import (
    ChatHistoryTurn,
    ChatRequest,
    ChatUseCase,
)
from persistant.interfaces.api.deps import get_access_token, get_chat_use_case
from persistant.interfaces.schemas.chat import ChatMessageRequest, ChatMessageResponse

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post(
    "/messages",
    response_model=ChatMessageResponse,
    summary="Send a chat message (uses caller's AI API key)",
)
async def post_chat_message(
    body: ChatMessageRequest,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[ChatUseCase, Depends(get_chat_use_case)],
) -> ChatMessageResponse:
    """Complete a chat turn with the caller's stored OpenAI key.

    Args:
        body: Message and optional history.
        access_token: Bearer session token.
        use_case: Injected chat use case.

    Returns:
        ChatMessageResponse: Assistant reply (never includes API keys).
    """
    result = await use_case.execute(
        ChatRequest(
            access_token=access_token,
            message=body.message,
            history=[
                ChatHistoryTurn(role=turn.role, content=turn.content)
                for turn in body.history
            ],
        )
    )
    return ChatMessageResponse(reply=result.reply)
