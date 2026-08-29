"""Resolve the current authenticated user from a bearer token."""

from persistant.application.auth_helpers import hash_token
from persistant.application.dto.auth import CurrentUserResult
from persistant.domain.exceptions import UnauthenticatedError
from persistant.domain.ports.session_repository_port import SessionRepositoryPort
from persistant.domain.ports.user_repository_port import UserRepositoryPort


class GetMeUseCase:
    """Return the profile for the caller identified by a bearer token.

    Args:
        users: User repository.
        sessions: Session repository.
    """

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions

    async def execute(self, access_token: str) -> CurrentUserResult:
        """Resolve the authenticated user.

        Args:
            access_token: Raw bearer token from the Authorization header.

        Returns:
            CurrentUserResult: User profile snapshot.

        Raises:
            UnauthenticatedError: When the token is missing, unknown, or expired.
        """
        if not access_token.strip():
            raise UnauthenticatedError("Authentication required.")

        session = await self._sessions.get_by_token_hash(hash_token(access_token))
        if session is None or session.is_expired():
            raise UnauthenticatedError("Invalid or expired session.")

        user = await self._users.get_by_id(session.user_id)
        if user is None:
            raise UnauthenticatedError("Invalid or expired session.")

        return CurrentUserResult(
            id=user.id,
            email=user.email,
            display_name=user.display_name,
            avatar_url=user.avatar_url,
        )
