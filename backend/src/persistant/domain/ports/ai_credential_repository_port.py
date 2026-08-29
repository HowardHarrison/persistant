"""Port for persisting encrypted per-user AI API credentials."""

from typing import Protocol
from uuid import UUID

from persistant.domain.entities.ai_credential import AiCredentialStatus


class AiCredentialRepositoryPort(Protocol):
    """Store and retrieve user AI credentials (ciphertext at rest)."""

    async def get_status(self, user_id: UUID) -> AiCredentialStatus | None:
        """Return non-secret status for the user's credential, if any.

        Args:
            user_id: Owning user id.

        Returns:
            Status metadata, or None when not configured.
        """
        ...

    async def upsert(self, user_id: UUID, provider: str, api_key: str) -> AiCredentialStatus:
        """Encrypt and save (or replace) the user's API key.

        Args:
            user_id: Owning user id.
            provider: Provider slug (e.g. ``openai``).
            api_key: Plaintext API key (never logged).

        Returns:
            Updated non-secret status.
        """
        ...

    async def delete(self, user_id: UUID) -> None:
        """Remove the user's stored credential if present.

        Args:
            user_id: Owning user id.
        """
        ...

    async def get_plaintext(self, user_id: UUID) -> str | None:
        """Decrypt the API key for in-process AI use only.

        Args:
            user_id: Owning user id.

        Returns:
            Plaintext key, or None when not configured.
        """
        ...
