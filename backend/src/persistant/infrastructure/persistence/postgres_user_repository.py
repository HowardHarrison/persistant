"""PostgreSQL user repository (async SQLAlchemy)."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from persistant.domain.entities.user import User
from persistant.domain.exceptions import ConflictError, NotFoundError
from persistant.infrastructure.persistence.models import UserRow


class PostgresUserRepository:
    """Persist users in PostgreSQL.

    Args:
        session_factory: Async SQLAlchemy session factory.
    """

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def get_by_id(self, user_id: UUID) -> User | None:
        """Fetch a user by id."""
        async with self._session_factory() as session:
            row = await session.get(UserRow, user_id)
            return _to_entity(row) if row is not None else None

    async def get_by_email(self, email: str) -> User | None:
        """Fetch a user by normalized email."""
        async with self._session_factory() as session:
            result = await session.execute(select(UserRow).where(UserRow.email == email))
            row = result.scalar_one_or_none()
            return _to_entity(row) if row is not None else None

    async def add(self, user: User) -> User:
        """Persist a new user.

        Raises:
            ConflictError: When the email is already registered.
        """
        row = UserRow(
            id=user.id,
            email=user.email,
            display_name=user.display_name,
            password_hash=user.password_hash,
            created_at=user.created_at,
            avatar_url=user.avatar_url,
        )
        async with self._session_factory() as session:
            session.add(row)
            try:
                await session.commit()
            except IntegrityError as exc:
                await session.rollback()
                raise ConflictError("An account with this email already exists.") from exc
            return user

    async def update(self, user: User) -> User:
        """Persist updates to an existing user.

        Raises:
            NotFoundError: When the user id is unknown.
        """
        async with self._session_factory() as session:
            row = await session.get(UserRow, user.id)
            if row is None:
                raise NotFoundError("User not found.")
            row.display_name = user.display_name
            row.avatar_url = user.avatar_url
            row.password_hash = user.password_hash
            await session.commit()
            return user


def _to_entity(row: UserRow) -> User:
    """Map an ORM row to the domain user entity."""
    return User(
        id=row.id,
        email=row.email,
        display_name=row.display_name,
        password_hash=row.password_hash,
        created_at=row.created_at,
        avatar_url=row.avatar_url,
    )
