"""HTTP schemas for AI credential settings."""

from typing import Literal

from pydantic import BaseModel, Field


class AiCredentialStatusResponse(BaseModel):
    """Client-safe AI credential status (never includes the raw key)."""

    configured: bool = Field(..., description="Whether an API key is stored")
    provider: str | None = Field(None, description="Configured provider slug")
    key_hint: str | None = Field(None, description="Masked key hint for UI")


class SaveAiCredentialRequest(BaseModel):
    """Body for saving a user AI API key."""

    provider: Literal["openai"] = Field(..., description="AI provider identifier")
    api_key: str = Field(..., min_length=8, max_length=512, description="Provider API key")
