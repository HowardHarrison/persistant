"""Domain metadata for a stored (encrypted) user AI credential."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(slots=True, frozen=True)
class AiCredentialStatus:
    """Non-secret view of a user's AI API credential.

    Attributes:
        user_id: Owning user.
        provider: Provider identifier (e.g. ``openai``).
        key_hint: Masked hint safe to show in UI (never full key).
        updated_at: Last update time (UTC).
    """

    user_id: UUID
    provider: str
    key_hint: str
    updated_at: datetime
