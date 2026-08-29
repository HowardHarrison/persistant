"""Use cases for reading/writing the caller's AI API credential."""

from uuid import UUID

from persistant.application.dto.ai_credential import (
    AiCredentialStatusResult,
    SaveAiCredentialCommand,
)
from persistant.application.resolve_user import resolve_user_id
from persistant.domain.exceptions import NotFoundError, ValidationAppError
from persistant.domain.ports.ai_credential_repository_port import AiCredentialRepositoryPort
from persistant.domain.ports.session_repository_port import SessionRepositoryPort
from persistant.domain.ports.user_repository_port import UserRepositoryPort

ALLOWED_PROVIDERS = frozenset({"openai"})


class GetAiCredentialStatusUseCase:
    """Return whether the caller has configured an AI API key."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        credentials: AiCredentialRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._credentials = credentials

    async def execute(self, access_token: str) -> AiCredentialStatusResult:
        """Load credential status for the authenticated user."""
        user_id = await resolve_user_id(
            access_token,
            users=self._users,
            sessions=self._sessions,
        )
        status = await self._credentials.get_status(user_id)
        if status is None:
            return AiCredentialStatusResult(
                configured=False,
                provider=None,
                key_hint=None,
            )
        return AiCredentialStatusResult(
            configured=True,
            provider=status.provider,
            key_hint=status.key_hint,
        )


class SaveAiCredentialUseCase:
    """Encrypt and store the caller's AI API key."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        credentials: AiCredentialRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._credentials = credentials

    async def execute(self, command: SaveAiCredentialCommand) -> None:
        """Validate and upsert the encrypted credential."""
        provider = command.provider.strip().lower()
        api_key = command.api_key.strip()
        if provider not in ALLOWED_PROVIDERS:
            raise ValidationAppError("Unsupported AI provider.")
        if len(api_key) < 8:
            raise ValidationAppError("API key is too short.")

        user_id = await resolve_user_id(
            command.access_token,
            users=self._users,
            sessions=self._sessions,
        )
        await self._credentials.upsert(user_id, provider, api_key)


class DeleteAiCredentialUseCase:
    """Remove the caller's stored AI API key."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        credentials: AiCredentialRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._credentials = credentials

    async def execute(self, access_token: str) -> None:
        """Delete credential for the authenticated user."""
        user_id = await resolve_user_id(
            access_token,
            users=self._users,
            sessions=self._sessions,
        )
        await self._credentials.delete(user_id)


class GetDecryptedAiApiKeyUseCase:
    """Decrypt a user's API key for in-process AI adapters (never HTTP)."""

    def __init__(self, credentials: AiCredentialRepositoryPort) -> None:
        self._credentials = credentials

    async def execute(self, user_id: UUID) -> str:
        """Return plaintext API key for ``user_id``.

        Raises:
            NotFoundError: When the user has not configured a key.
        """
        plaintext = await self._credentials.get_plaintext(user_id)
        if plaintext is None:
            raise NotFoundError("AI API key is not configured.")
        return plaintext
