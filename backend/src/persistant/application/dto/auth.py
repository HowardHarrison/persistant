"""Auth-related application DTOs."""

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class SignUpCommand:
    """Command to register a new user.

    Attributes:
        email: Candidate email address.
        password: Plaintext password (never logged or persisted).
        display_name: Public display name.
    """

    email: str
    password: str
    display_name: str


@dataclass(frozen=True, slots=True)
class LogInCommand:
    """Command to authenticate an existing user.

    Attributes:
        email: Account email.
        password: Plaintext password candidate.
    """

    email: str
    password: str


@dataclass(frozen=True, slots=True)
class AuthTokenResult:
    """Result of a successful sign-up or log-in.

    Attributes:
        access_token: Opaque bearer token for the client.
        token_type: Always ``bearer``.
        display_name: Authenticated user's display name.
        expires_in: Seconds until the session expires.
        user_id: Authenticated user id.
    """

    access_token: str
    token_type: str
    display_name: str
    expires_in: int
    user_id: UUID


@dataclass(frozen=True, slots=True)
class CurrentUserResult:
    """Authenticated user profile snapshot.

    Attributes:
        id: User id.
        email: Account email.
        display_name: Public display name.
    """

    id: UUID
    email: str
    display_name: str
