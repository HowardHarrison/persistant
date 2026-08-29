"""In-memory AI credential repository (tests / memory persistence mode)."""

from datetime import UTC, datetime
from uuid import UUID

from persistant.application.ai_credential_helpers import build_key_hint
from persistant.domain.entities.ai_credential import AiCredentialStatus
from persistant.domain.ports.secret_cipher_port import SecretCipherPort


class InMemoryAiCredentialRepository:
    """Process-lifetime encrypted credential store for tests.

    Args:
        cipher: Secret cipher used for encrypt/decrypt.
    """

    def __init__(self, cipher: SecretCipherPort) -> None:
        self._cipher = cipher
        self._rows: dict[UUID, tuple[str, str, str, datetime]] = {}

    async def get_status(self, user_id: UUID) -> AiCredentialStatus | None:
        """Return non-secret status for the user's credential, if any."""
        row = self._rows.get(user_id)
        if row is None:
            return None
        provider, _ciphertext, hint, updated_at = row
        return AiCredentialStatus(
            user_id=user_id,
            provider=provider,
            key_hint=hint,
            updated_at=updated_at,
        )

    async def upsert(self, user_id: UUID, provider: str, api_key: str) -> AiCredentialStatus:
        """Encrypt and save (or replace) the user's API key."""
        hint = build_key_hint(api_key)
        ciphertext = self._cipher.encrypt(api_key)
        now = datetime.now(UTC)
        self._rows[user_id] = (provider, ciphertext, hint, now)
        return AiCredentialStatus(
            user_id=user_id,
            provider=provider,
            key_hint=hint,
            updated_at=now,
        )

    async def delete(self, user_id: UUID) -> None:
        """Remove the user's stored credential if present."""
        self._rows.pop(user_id, None)

    async def get_plaintext(self, user_id: UUID) -> str | None:
        """Decrypt the API key for in-process AI use only."""
        row = self._rows.get(user_id)
        if row is None:
            return None
        _provider, ciphertext, _hint, _updated = row
        return self._cipher.decrypt(ciphertext)
