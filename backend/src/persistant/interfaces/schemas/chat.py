"""HTTP schemas for chat completions."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ChatHistoryTurnRequest(BaseModel):
    """One prior chat turn from the client."""

    role: Literal["user", "assistant"] = Field(..., description="Turn speaker role")
    content: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="Turn text (1–4000 chars)",
    )

    @field_validator("content")
    @classmethod
    def strip_content(cls, value: str) -> str:
        """Trim whitespace; empty after trim fails min_length on re-check."""
        stripped = value.strip()
        if not stripped:
            raise ValueError("content must not be blank")
        if len(stripped) > 4000:
            raise ValueError("content must be at most 4000 characters")
        return stripped


class ChatMessageRequest(BaseModel):
    """Body for ``POST /chat/messages``."""

    message: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="New user message (1–4000 chars after trim)",
    )
    history: list[ChatHistoryTurnRequest] = Field(
        default_factory=list,
        max_length=40,
        description="Optional prior turns (max 40)",
    )

    @field_validator("message")
    @classmethod
    def strip_message(cls, value: str) -> str:
        """Trim the user message; reject blank after trim."""
        stripped = value.strip()
        if not stripped:
            raise ValueError("message must not be blank")
        if len(stripped) > 4000:
            raise ValueError("message must be at most 4000 characters")
        return stripped


class ChatMessageResponse(BaseModel):
    """Successful chat completion payload."""

    reply: str = Field(..., description="Assistant reply text")
