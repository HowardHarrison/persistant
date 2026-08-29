"""Auth session entity binding a bearer token to a user."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4


@dataclass(slots=True)
class AuthSession:
    """Server-side session for an authenticated user.

    Attributes:
        id: Session identifier.
        user_id: Owning user id.
        token_hash: SHA-256 hash of the opaque bearer token (never store raw).
        expires_at: Absolute expiry timestamp (UTC).
        created_at: Creation timestamp (UTC).
    """

    user_id: UUID
    token_hash: str
    expires_at: datetime
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def is_expired(self, now: datetime | None = None) -> bool:
        """Return True when the session has passed its expiry.

        Args:
            now: Optional clock override (UTC). Defaults to current UTC time.

        Returns:
            bool: Whether the session is expired.
        """
        current = now or datetime.now(UTC)
        return current >= self.expires_at
