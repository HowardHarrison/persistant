"""Shared auth helpers for normalizing credentials and issuing sessions."""

from datetime import UTC, datetime, timedelta
from hashlib import sha256
from secrets import token_urlsafe

from persistant.domain.entities.auth_session import AuthSession
from persistant.domain.entities.user import User
from persistant.domain.exceptions import ValidationAppError
from persistant.domain.ports.session_repository_port import SessionRepositoryPort

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128
MIN_DISPLAY_NAME_LENGTH = 1
MAX_DISPLAY_NAME_LENGTH = 80


def normalize_email(email: str) -> str:
    """Normalize an email for storage and lookup.

    Args:
        email: Raw email input.

    Returns:
        str: Lowercased, trimmed email.
    """
    return email.strip().lower()


def normalize_display_name(display_name: str) -> str:
    """Trim and validate a display name.

    Args:
        display_name: Raw display name.

    Returns:
        str: Trimmed display name.

    Raises:
        ValidationAppError: When the name is empty or too long.
    """
    trimmed = display_name.strip()
    if not (MIN_DISPLAY_NAME_LENGTH <= len(trimmed) <= MAX_DISPLAY_NAME_LENGTH):
        raise ValidationAppError(
            f"Display name must be {MIN_DISPLAY_NAME_LENGTH}–"
            f"{MAX_DISPLAY_NAME_LENGTH} characters."
        )
    return trimmed


def validate_password(password: str) -> None:
    """Validate password length rules.

    Args:
        password: Plaintext password.

    Raises:
        ValidationAppError: When the password is too short or too long.
    """
    if not (MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH):
        raise ValidationAppError(
            f"Password must be {MIN_PASSWORD_LENGTH}–{MAX_PASSWORD_LENGTH} characters."
        )


def hash_token(raw_token: str) -> str:
    """Hash an opaque bearer token for at-rest storage.

    Args:
        raw_token: Raw bearer token string.

    Returns:
        str: Hex-encoded SHA-256 digest.
    """
    return sha256(raw_token.encode("utf-8")).hexdigest()


async def issue_session(
    *,
    user: User,
    sessions: SessionRepositoryPort,
    ttl_seconds: int,
) -> tuple[str, AuthSession]:
    """Create a new auth session and return the raw token plus entity.

    Args:
        user: Authenticated user.
        sessions: Session repository.
        ttl_seconds: Session lifetime in seconds.

    Returns:
        tuple[str, AuthSession]: Raw access token and persisted session.
    """
    raw_token = token_urlsafe(32)
    expires_at = datetime.now(UTC) + timedelta(seconds=ttl_seconds)
    session = AuthSession(
        user_id=user.id,
        token_hash=hash_token(raw_token),
        expires_at=expires_at,
    )
    await sessions.add(session)
    return raw_token, session
