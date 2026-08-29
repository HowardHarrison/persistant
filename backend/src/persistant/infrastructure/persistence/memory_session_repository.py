"""In-memory auth session repository for local MVP (process lifetime)."""

from uuid import UUID

from persistant.domain.entities.auth_session import AuthSession


class InMemorySessionRepository:
    """Thread-unsafe in-memory session store for local demo and tests.

    Stores token hashes only. Swap for PostgreSQL when ready.
    """

    def __init__(self) -> None:
        self._by_token_hash: dict[str, AuthSession] = {}

    async def add(self, session: AuthSession) -> AuthSession:
        """Persist a new session.

        Args:
            session: Session entity to store.

        Returns:
            The stored session.
        """
        self._by_token_hash[session.token_hash] = session
        return session

    async def get_by_token_hash(self, token_hash: str) -> AuthSession | None:
        """Fetch a session by token hash.

        Args:
            token_hash: SHA-256 hash of the bearer token.

        Returns:
            AuthSession if found, otherwise None.
        """
        return self._by_token_hash.get(token_hash)

    async def delete_by_token_hash(self, token_hash: str) -> bool:
        """Revoke a session by token hash.

        Args:
            token_hash: SHA-256 hash of the bearer token.

        Returns:
            bool: True when a session was removed.
        """
        return self._by_token_hash.pop(token_hash, None) is not None

    async def delete_by_user_id(self, user_id: UUID) -> int:
        """Revoke all sessions for a user.

        Args:
            user_id: Owning user id.

        Returns:
            int: Number of sessions removed.
        """
        to_delete = [
            token_hash
            for token_hash, session in self._by_token_hash.items()
            if session.user_id == user_id
        ]
        for token_hash in to_delete:
            del self._by_token_hash[token_hash]
        return len(to_delete)
