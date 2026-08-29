"""DTOs for AI credential settings use cases."""

from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class AiCredentialStatusResult:
    """Client-safe credential status.

    Attributes:
        configured: Whether a key is stored.
        provider: Provider slug when configured.
        key_hint: Masked hint when configured.
    """

    configured: bool
    provider: str | None
    key_hint: str | None


@dataclass(slots=True, frozen=True)
class SaveAiCredentialCommand:
    """Command to save a user's AI API key.

    Attributes:
        access_token: Bearer token identifying the caller.
        provider: Provider slug (e.g. ``openai``).
        api_key: Plaintext API key.
    """

    access_token: str
    provider: str
    api_key: str
