"""PostgreSQL Progress repositories (async SQLAlchemy)."""

from datetime import UTC, date, datetime
from uuid import UUID, uuid4

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from persistant.domain.entities.progress import CalendarActivity, Habit, JournalEntry
from persistant.domain.exceptions import NotFoundError
from persistant.infrastructure.persistence.models import (
    CalendarActivityRow,
    HabitCheckinRow,
    HabitRow,
    JournalEntryRow,
)


def _month_range_utc(year: int, month: int) -> tuple[datetime, datetime]:
    """Return half-open ``[start, end)`` UTC bounds for a calendar month."""
    start = datetime(year, month, 1, tzinfo=UTC)
    if month == 12:
        end = datetime(year + 1, 1, 1, tzinfo=UTC)
    else:
        end = datetime(year, month + 1, 1, tzinfo=UTC)
    return start, end


class PostgresCalendarActivityRepository:
    """Persist calendar activities in PostgreSQL.

    Args:
        session_factory: Async SQLAlchemy session factory.
    """

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def list_for_month(
        self,
        user_id: UUID,
        year: int,
        month: int,
    ) -> list[CalendarActivity]:
        """List activities whose ``starts_at`` falls in the given UTC month."""
        start, end = _month_range_utc(year, month)
        async with self._session_factory() as session:
            result = await session.execute(
                select(CalendarActivityRow)
                .where(
                    CalendarActivityRow.user_id == user_id,
                    CalendarActivityRow.starts_at >= start,
                    CalendarActivityRow.starts_at < end,
                )
                .order_by(CalendarActivityRow.starts_at.asc())
            )
            return [_activity_to_entity(row) for row in result.scalars().all()]

    async def get(self, user_id: UUID, activity_id: UUID) -> CalendarActivity | None:
        """Fetch one activity owned by the user."""
        async with self._session_factory() as session:
            result = await session.execute(
                select(CalendarActivityRow).where(
                    CalendarActivityRow.id == activity_id,
                    CalendarActivityRow.user_id == user_id,
                )
            )
            row = result.scalar_one_or_none()
            return _activity_to_entity(row) if row is not None else None

    async def add(self, activity: CalendarActivity) -> CalendarActivity:
        """Persist a new activity."""
        row = CalendarActivityRow(
            id=activity.id,
            user_id=activity.user_id,
            title=activity.title,
            notes=activity.notes,
            starts_at=activity.starts_at,
            ends_at=activity.ends_at,
            created_at=activity.created_at or datetime.now(UTC),
        )
        async with self._session_factory() as session:
            session.add(row)
            await session.commit()
            return _activity_to_entity(row)

    async def update(self, activity: CalendarActivity) -> CalendarActivity:
        """Update an existing activity.

        Raises:
            NotFoundError: When the activity does not exist for this user.
        """
        async with self._session_factory() as session:
            result = await session.execute(
                select(CalendarActivityRow).where(
                    CalendarActivityRow.id == activity.id,
                    CalendarActivityRow.user_id == activity.user_id,
                )
            )
            row = result.scalar_one_or_none()
            if row is None:
                raise NotFoundError("Calendar activity not found.")
            row.title = activity.title
            row.notes = activity.notes
            row.starts_at = activity.starts_at
            row.ends_at = activity.ends_at
            await session.commit()
            await session.refresh(row)
            return _activity_to_entity(row)

    async def delete(self, user_id: UUID, activity_id: UUID) -> bool:
        """Delete an activity; return True if removed."""
        async with self._session_factory() as session:
            result = await session.execute(
                delete(CalendarActivityRow).where(
                    CalendarActivityRow.id == activity_id,
                    CalendarActivityRow.user_id == user_id,
                )
            )
            await session.commit()
            return bool(result.rowcount)

    async def count_for_month(self, user_id: UUID, year: int, month: int) -> int:
        """Count activities in a UTC month."""
        start, end = _month_range_utc(year, month)
        async with self._session_factory() as session:
            result = await session.execute(
                select(func.count())
                .select_from(CalendarActivityRow)
                .where(
                    CalendarActivityRow.user_id == user_id,
                    CalendarActivityRow.starts_at >= start,
                    CalendarActivityRow.starts_at < end,
                )
            )
            return int(result.scalar_one())


class PostgresHabitRepository:
    """Persist habits and check-ins in PostgreSQL.

    Habit delete is a hard delete; check-ins cascade via FK.
    Check-in is idempotent on unique ``(habit_id, day)``.

    Args:
        session_factory: Async SQLAlchemy session factory.
    """

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def list_active(self, user_id: UUID) -> list[Habit]:
        """List active habits for the user."""
        async with self._session_factory() as session:
            result = await session.execute(
                select(HabitRow)
                .where(HabitRow.user_id == user_id, HabitRow.active.is_(True))
                .order_by(HabitRow.created_at.asc(), HabitRow.name.asc())
            )
            return [_habit_to_entity(row) for row in result.scalars().all()]

    async def get(self, user_id: UUID, habit_id: UUID) -> Habit | None:
        """Fetch one habit owned by the user."""
        async with self._session_factory() as session:
            result = await session.execute(
                select(HabitRow).where(
                    HabitRow.id == habit_id,
                    HabitRow.user_id == user_id,
                )
            )
            row = result.scalar_one_or_none()
            return _habit_to_entity(row) if row is not None else None

    async def add(self, habit: Habit) -> Habit:
        """Persist a new habit."""
        row = HabitRow(
            id=habit.id,
            user_id=habit.user_id,
            name=habit.name,
            active=habit.active,
            created_at=habit.created_at or datetime.now(UTC),
        )
        async with self._session_factory() as session:
            session.add(row)
            await session.commit()
            return _habit_to_entity(row)

    async def delete(self, user_id: UUID, habit_id: UUID) -> bool:
        """Hard-delete a habit (check-ins cascade via FK); return True if removed."""
        async with self._session_factory() as session:
            result = await session.execute(
                delete(HabitRow).where(
                    HabitRow.id == habit_id,
                    HabitRow.user_id == user_id,
                )
            )
            await session.commit()
            return bool(result.rowcount)

    async def count_active(self, user_id: UUID) -> int:
        """Count active habits."""
        async with self._session_factory() as session:
            result = await session.execute(
                select(func.count())
                .select_from(HabitRow)
                .where(HabitRow.user_id == user_id, HabitRow.active.is_(True))
            )
            return int(result.scalar_one())

    async def is_checked_in(self, user_id: UUID, habit_id: UUID, day: date) -> bool:
        """Whether the habit was checked in on ``day``."""
        async with self._session_factory() as session:
            result = await session.execute(
                select(HabitCheckinRow.id).where(
                    HabitCheckinRow.habit_id == habit_id,
                    HabitCheckinRow.user_id == user_id,
                    HabitCheckinRow.day == day,
                )
            )
            return result.scalar_one_or_none() is not None

    async def check_in(self, user_id: UUID, habit_id: UUID, day: date) -> None:
        """Record a check-in (idempotent on unique habit_id + day).

        No-ops when the habit is missing or not owned by ``user_id``.
        Duplicate inserts are swallowed via IntegrityError.
        """
        async with self._session_factory() as session:
            habit = await session.execute(
                select(HabitRow.id).where(
                    HabitRow.id == habit_id,
                    HabitRow.user_id == user_id,
                )
            )
            if habit.scalar_one_or_none() is None:
                return
            session.add(
                HabitCheckinRow(
                    id=uuid4(),
                    habit_id=habit_id,
                    user_id=user_id,
                    day=day,
                    created_at=datetime.now(UTC),
                )
            )
            try:
                await session.commit()
            except IntegrityError:
                await session.rollback()

    async def count_checked_in_on(self, user_id: UUID, day: date) -> int:
        """Count habits checked in on ``day``."""
        async with self._session_factory() as session:
            result = await session.execute(
                select(func.count())
                .select_from(HabitCheckinRow)
                .where(
                    HabitCheckinRow.user_id == user_id,
                    HabitCheckinRow.day == day,
                )
            )
            return int(result.scalar_one())


class PostgresJournalEntryRepository:
    """Persist life-journal entries in PostgreSQL.

    Args:
        session_factory: Async SQLAlchemy session factory.
    """

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def list_entries(self, user_id: UUID) -> list[JournalEntry]:
        """List journal entries newest-first by entry_date then updated_at."""
        async with self._session_factory() as session:
            result = await session.execute(
                select(JournalEntryRow)
                .where(JournalEntryRow.user_id == user_id)
                .order_by(
                    JournalEntryRow.entry_date.desc(),
                    JournalEntryRow.updated_at.desc(),
                )
            )
            return [_journal_to_entity(row) for row in result.scalars().all()]

    async def get(self, user_id: UUID, entry_id: UUID) -> JournalEntry | None:
        """Fetch one entry owned by the user."""
        async with self._session_factory() as session:
            result = await session.execute(
                select(JournalEntryRow).where(
                    JournalEntryRow.id == entry_id,
                    JournalEntryRow.user_id == user_id,
                )
            )
            row = result.scalar_one_or_none()
            return _journal_to_entity(row) if row is not None else None

    async def add(self, entry: JournalEntry) -> JournalEntry:
        """Persist a new entry."""
        now = datetime.now(UTC)
        row = JournalEntryRow(
            id=entry.id,
            user_id=entry.user_id,
            title=entry.title,
            body=entry.body,
            entry_date=entry.entry_date,
            updated_at=entry.updated_at or now,
            created_at=entry.created_at or now,
        )
        async with self._session_factory() as session:
            session.add(row)
            await session.commit()
            return _journal_to_entity(row)

    async def update(self, entry: JournalEntry) -> JournalEntry:
        """Update an existing entry.

        Raises:
            NotFoundError: When the entry does not exist for this user.
        """
        async with self._session_factory() as session:
            result = await session.execute(
                select(JournalEntryRow).where(
                    JournalEntryRow.id == entry.id,
                    JournalEntryRow.user_id == entry.user_id,
                )
            )
            row = result.scalar_one_or_none()
            if row is None:
                raise NotFoundError("Journal entry not found.")
            row.title = entry.title
            row.body = entry.body
            row.entry_date = entry.entry_date
            row.updated_at = entry.updated_at or datetime.now(UTC)
            await session.commit()
            await session.refresh(row)
            return _journal_to_entity(row)

    async def delete(self, user_id: UUID, entry_id: UUID) -> bool:
        """Delete an entry; return True if removed."""
        async with self._session_factory() as session:
            result = await session.execute(
                delete(JournalEntryRow).where(
                    JournalEntryRow.id == entry_id,
                    JournalEntryRow.user_id == user_id,
                )
            )
            await session.commit()
            return bool(result.rowcount)

    async def count(self, user_id: UUID) -> int:
        """Count journal entries."""
        async with self._session_factory() as session:
            result = await session.execute(
                select(func.count())
                .select_from(JournalEntryRow)
                .where(JournalEntryRow.user_id == user_id)
            )
            return int(result.scalar_one())


def _activity_to_entity(row: CalendarActivityRow) -> CalendarActivity:
    """Map an ORM calendar row to the domain entity."""
    return CalendarActivity(
        id=row.id,
        user_id=row.user_id,
        title=row.title,
        notes=row.notes,
        starts_at=row.starts_at,
        ends_at=row.ends_at,
        created_at=row.created_at,
    )


def _habit_to_entity(row: HabitRow) -> Habit:
    """Map an ORM habit row to the domain entity."""
    return Habit(
        id=row.id,
        user_id=row.user_id,
        name=row.name,
        active=row.active,
        created_at=row.created_at,
    )


def _journal_to_entity(row: JournalEntryRow) -> JournalEntry:
    """Map an ORM journal row to the domain entity."""
    return JournalEntry(
        id=row.id,
        user_id=row.user_id,
        title=row.title,
        body=row.body,
        entry_date=row.entry_date,
        updated_at=row.updated_at,
        created_at=row.created_at,
    )
