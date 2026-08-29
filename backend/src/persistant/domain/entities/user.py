"""User entity for email/password authentication."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4


@dataclass(slots=True)
class User:
    """Registered application user.

    Attributes:
        id: Stable user identifier.
        email: Unique normalized email address.
        display_name: Public display name.
        password_hash: Bcrypt (or compatible) password hash — never plaintext.
        created_at: Creation timestamp (UTC).
        avatar_url: Public API path to avatar image, or None.
    """

    email: str
    display_name: str
    password_hash: str
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    avatar_url: str | None = None
