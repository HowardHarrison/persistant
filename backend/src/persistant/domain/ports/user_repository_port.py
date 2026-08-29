"""Port for persisting and looking up users."""

from typing import Protocol
from uuid import UUID

from persistant.domain.entities.user import User


class UserRepositoryPort(Protocol):
    """Contract for user storage adapters."""

    async def get_by_id(self, user_id: UUID) -> User | None:
        """Fetch a user by id.

        Args:
            user_id: User identifier.

        Returns:
            User if found, otherwise None.
        """
        ...

    async def get_by_email(self, email: str) -> User | None:
        """Fetch a user by normalized email.

        Args:
            email: Normalized email address.

        Returns:
            User if found, otherwise None.
        """
        ...

    async def add(self, user: User) -> User:
        """Persist a new user.

        Args:
            user: User entity to store.

        Returns:
            The stored user.
        """
        ...

    async def update(self, user: User) -> User:
        """Persist updates to an existing user.

        Args:
            user: User entity with updated fields.

        Returns:
            The stored user.
        """
        ...
