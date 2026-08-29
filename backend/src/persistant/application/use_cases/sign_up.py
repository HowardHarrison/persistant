"""Sign-up use case: register a user and issue a session."""

from persistant.application.auth_helpers import (
    issue_session,
    normalize_display_name,
    normalize_email,
    validate_password,
)
from persistant.application.dto.auth import AuthTokenResult, SignUpCommand
from persistant.domain.entities.user import User
from persistant.domain.exceptions import ConflictError
from persistant.domain.ports.password_hasher_port import PasswordHasherPort
from persistant.domain.ports.session_repository_port import SessionRepositoryPort
from persistant.domain.ports.user_repository_port import UserRepositoryPort


class SignUpUseCase:
    """Register a new user with email/password and return a bearer session.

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

    async def execute(self, command: SignUpCommand) -> AuthTokenResult:
        """Create a user account and issue an access token.

        Args:
            command: Sign-up input.

        Returns:
            AuthTokenResult: Bearer token payload for the client.

        Raises:
            ValidationAppError: When fields fail validation.
            ConflictError: When the email is already registered.
        """
        email = normalize_email(command.email)
        display_name = normalize_display_name(command.display_name)
        validate_password(command.password)

        if await self._users.get_by_email(email) is not None:
            raise ConflictError("An account with this email already exists.")

        user = User(
            email=email,
            display_name=display_name,
            password_hash=self._password_hasher.hash(command.password),
        )
        await self._users.add(user)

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
