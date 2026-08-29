"""Log-out use case: revoke the caller's session token."""

from persistant.application.auth_helpers import hash_token
from persistant.domain.exceptions import UnauthenticatedError
from persistant.domain.ports.session_repository_port import SessionRepositoryPort


class LogOutUseCase:
    """Invalidate the bearer session for the current request.

    Args:
        sessions: Session repository.
    """

    def __init__(self, sessions: SessionRepositoryPort) -> None:
        self._sessions = sessions

    async def execute(self, access_token: str) -> None:
        """Revoke the session associated with ``access_token``.

        Args:
            access_token: Raw bearer token from the Authorization header.

        Raises:
            UnauthenticatedError: When the token is missing or unknown.
        """
        if not access_token.strip():
            raise UnauthenticatedError("Authentication required.")

        revoked = await self._sessions.delete_by_token_hash(hash_token(access_token))
        if not revoked:
            raise UnauthenticatedError("Invalid or expired session.")
