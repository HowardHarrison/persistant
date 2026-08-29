"""Async SQLAlchemy engine factory for PostgreSQL / pgvector.

Vector extension setup and migrations will be added when the database is
provisioned. This module only centralizes engine creation.
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from persistant.config import Settings


def create_engine(settings: Settings) -> AsyncEngine:
    """Create an async SQLAlchemy engine from settings.

    Args:
        settings: Application settings containing ``database_url``.

    Returns:
        AsyncEngine: Configured async engine instance.
    """
    return create_async_engine(
        settings.database_url,
        echo=settings.debug,
        pool_pre_ping=True,
    )


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Build a session factory bound to the given engine.

    Args:
        engine: Async SQLAlchemy engine.

    Returns:
        async_sessionmaker: Factory producing ``AsyncSession`` instances.
    """
    return async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


@asynccontextmanager
async def session_scope(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncSession]:
    """Yield a session and commit/rollback appropriately.

    Args:
        session_factory: Factory used to open a new session.

    Yields:
        AsyncSession: Active database session.
    """
    session = session_factory()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
