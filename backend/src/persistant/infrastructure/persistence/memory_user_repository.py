"""In-memory user repository for local MVP (process lifetime)."""

from uuid import UUID

from persistant.domain.entities.user import User
from persistant.domain.exceptions import ConflictError, NotFoundError


class InMemoryUserRepository:
    """Thread-unsafe in-memory user store for local demo and tests.

    Persists only for the process lifetime. Swap for PostgreSQL when ready.
    """

    def __init__(self) -> None:
        self._by_id: dict[UUID, User] = {}
        self._by_email: dict[str, UUID] = {}

    async def get_by_id(self, user_id: UUID) -> User | None:
        """Fetch a user by id.

        Args:
            user_id: User identifier.

        Returns:
            User if found, otherwise None.
        """
        return self._by_id.get(user_id)

    async def get_by_email(self, email: str) -> User | None:
        """Fetch a user by normalized email.

        Args:
            email: Normalized email address.

        Returns:
            User if found, otherwise None.
        """
        user_id = self._by_email.get(email)
        if user_id is None:
            return None
        return self._by_id.get(user_id)

    async def add(self, user: User) -> User:
        """Persist a new user.

        Args:
            user: User entity to store.

        Returns:
            The stored user.

        Raises:
            ConflictError: When the email is already registered.
        """
        if user.email in self._by_email:
            raise ConflictError("An account with this email already exists.")
        self._by_id[user.id] = user
        self._by_email[user.email] = user.id
        return user

    async def update(self, user: User) -> User:
        """Persist updates to an existing user.

        Args:
            user: User entity with updated fields.

        Returns:
            The stored user.

        Raises:
            NotFoundError: When the user id is unknown.
        """
        if user.id not in self._by_id:
            raise NotFoundError("User not found.")
        self._by_id[user.id] = user
        self._by_email[user.email] = user.id
        return user
