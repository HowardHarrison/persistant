"""Resolve the authenticated user id from a bearer token."""

from uuid import UUID

from persistant.application.auth_helpers import hash_token
from persistant.domain.exceptions import UnauthenticatedError
from persistant.domain.ports.session_repository_port import SessionRepositoryPort
from persistant.domain.ports.user_repository_port import UserRepositoryPort


async def resolve_user_id(
    access_token: str,
    *,
    users: UserRepositoryPort,
    sessions: SessionRepositoryPort,
) -> UUID:
    """Map a bearer token to a durable user id.

    Args:
        access_token: Raw bearer token.
        users: User repository.
        sessions: Session repository.

    Returns:
        UUID of the authenticated user.

    Raises:
        UnauthenticatedError: When the session or user is invalid.
    """
    if not access_token.strip():
        raise UnauthenticatedError("Authentication required.")

    session = await sessions.get_by_token_hash(hash_token(access_token))
    if session is None or session.is_expired():
        raise UnauthenticatedError("Invalid or expired session.")

    user = await users.get_by_id(session.user_id)
    if user is None:
        raise UnauthenticatedError("Invalid or expired session.")

    return user.id
