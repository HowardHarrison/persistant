"""PostgreSQL AI credential repository with encrypt-at-rest."""

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from persistant.application.ai_credential_helpers import build_key_hint
from persistant.domain.entities.ai_credential import AiCredentialStatus
from persistant.domain.ports.secret_cipher_port import SecretCipherPort
from persistant.infrastructure.persistence.models import UserAiCredentialRow


class PostgresAiCredentialRepository:
    """Store encrypted AI API keys in PostgreSQL.

    Args:
        session_factory: Async SQLAlchemy session factory.
        cipher: Secret cipher used for encrypt/decrypt.
    """

    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        cipher: SecretCipherPort,
    ) -> None:
        self._session_factory = session_factory
        self._cipher = cipher

    async def get_status(self, user_id: UUID) -> AiCredentialStatus | None:
        """Return non-secret status for the user's credential, if any."""
        async with self._session_factory() as session:
            row = await session.get(UserAiCredentialRow, user_id)
            return _to_status(row) if row is not None else None

    async def upsert(self, user_id: UUID, provider: str, api_key: str) -> AiCredentialStatus:
        """Encrypt and save (or replace) the user's API key."""
        hint = build_key_hint(api_key)
        ciphertext = self._cipher.encrypt(api_key)
        now = datetime.now(UTC)
        async with self._session_factory() as session:
            row = await session.get(UserAiCredentialRow, user_id)
            if row is None:
                row = UserAiCredentialRow(
                    user_id=user_id,
                    provider=provider,
                    ciphertext=ciphertext,
                    key_hint=hint,
                    updated_at=now,
                )
                session.add(row)
            else:
                row.provider = provider
                row.ciphertext = ciphertext
                row.key_hint = hint
                row.updated_at = now
            await session.commit()
            return AiCredentialStatus(
                user_id=user_id,
                provider=provider,
                key_hint=hint,
                updated_at=now,
            )

    async def delete(self, user_id: UUID) -> None:
        """Remove the user's stored credential if present."""
        async with self._session_factory() as session:
            row = await session.get(UserAiCredentialRow, user_id)
            if row is not None:
                await session.delete(row)
                await session.commit()

    async def get_plaintext(self, user_id: UUID) -> str | None:
        """Decrypt the API key for in-process AI use only."""
        async with self._session_factory() as session:
            row = await session.get(UserAiCredentialRow, user_id)
            if row is None:
                return None
            return self._cipher.decrypt(row.ciphertext)


def _to_status(row: UserAiCredentialRow) -> AiCredentialStatus:
    """Map ORM row to domain status (no ciphertext)."""
    return AiCredentialStatus(
        user_id=row.user_id,
        provider=row.provider,
        key_hint=row.key_hint,
        updated_at=row.updated_at,
    )
