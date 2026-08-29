"""Log-in use case: verify credentials and issue a session."""

from persistant.application.auth_helpers import (
    issue_session,
    normalize_email,
    validate_password,
)
from persistant.application.dto.auth import AuthTokenResult, LogInCommand
from persistant.domain.exceptions import UnauthenticatedError
from persistant.domain.ports.password_hasher_port import PasswordHasherPort
from persistant.domain.ports.session_repository_port import SessionRepositoryPort
from persistant.domain.ports.user_repository_port import UserRepositoryPort


class LogInUseCase:
    """Authenticate an existing user and return a bearer session.

    Args:
        users: User repository.
        sessions: Session repository.
        password_hasher: Password hashing adapter.
        session_ttl_seconds: Lifetime of issued sessions.
    """

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        password_hasher: PasswordHasherPort,
        session_ttl_seconds: int,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._password_hasher = password_hasher
        self._session_ttl_seconds = session_ttl_seconds

    async def execute(self, command: LogInCommand) -> AuthTokenResult:
        """Verify credentials and issue an access token.

        Args:
            command: Log-in input.

        Returns:
            AuthTokenResult: Bearer token payload for the client.

        Raises:
            ValidationAppError: When password length is invalid.
            UnauthenticatedError: When email or password is wrong.
        """
        email = normalize_email(command.email)
        validate_password(command.password)

        user = await self._users.get_by_email(email)
        if user is None or not self._password_hasher.verify(
            command.password,
            user.password_hash,
        ):
            raise UnauthenticatedError("Invalid email or password.")

        access_token, _ = await issue_session(
            user=user,
            sessions=self._sessions,
            ttl_seconds=self._session_ttl_seconds,
        )
        return AuthTokenResult(
            access_token=access_token,
            token_type="bearer",
            display_name=user.display_name,
            expires_in=self._session_ttl_seconds,
            user_id=user.id,
        )
