"""Port for auth session persistence."""

from typing import Protocol
from uuid import UUID

from persistant.domain.entities.auth_session import AuthSession


class SessionRepositoryPort(Protocol):
    """Contract for auth session storage adapters."""

    async def add(self, session: AuthSession) -> AuthSession:
        """Persist a new session.

        Args:
            session: Session entity to store.

        Returns:
            The stored session.
        """
        ...

    async def get_by_token_hash(self, token_hash: str) -> AuthSession | None:
        """Fetch a session by token hash.

        Args:
            token_hash: SHA-256 hash of the bearer token.

        Returns:
            AuthSession if found, otherwise None.
        """
        ...

    async def delete_by_token_hash(self, token_hash: str) -> bool:
        """Revoke a session by token hash.

        Args:
            token_hash: SHA-256 hash of the bearer token.

        Returns:
            bool: True when a session was removed.
        """
        ...

    async def delete_by_user_id(self, user_id: UUID) -> int:
        """Revoke all sessions for a user.

        Args:
            user_id: Owning user id.

        Returns:
            int: Number of sessions removed.
        """
        ...
