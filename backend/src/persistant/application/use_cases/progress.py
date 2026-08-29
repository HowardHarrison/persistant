"""Progress use cases: hub, calendar, habits, journal."""

from calendar import monthrange
from datetime import UTC, date, datetime
from uuid import UUID

from persistant.application.dto.progress import (
    CalendarActivityResult,
    CalendarDayCount,
    CalendarMonthResult,
    HabitResult,
    HabitsListResult,
    JournalEntryResult,
    JournalListResult,
    ProgressHubResult,
)
from persistant.application.resolve_user import resolve_user_id
from persistant.domain.entities.progress import CalendarActivity, Habit, JournalEntry
from persistant.domain.exceptions import NotFoundError, ValidationAppError
from persistant.domain.ports.progress_repository_port import (
    CalendarActivityRepositoryPort,
    HabitRepositoryPort,
    JournalEntryRepositoryPort,
)
from persistant.domain.ports.session_repository_port import SessionRepositoryPort
from persistant.domain.ports.user_repository_port import UserRepositoryPort


def _today_utc() -> date:
    return datetime.now(UTC).date()


class GetProgressHubUseCase:
    """Aggregate counts for the Progress hub page."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        calendar: CalendarActivityRepositoryPort,
        habits: HabitRepositoryPort,
        journal: JournalEntryRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._calendar = calendar
        self._habits = habits
        self._journal = journal

    async def execute(self, access_token: str) -> ProgressHubResult:
        """Return hub summary for the current calendar month."""
        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        today = _today_utc()
        return ProgressHubResult(
            activity_count_month=await self._calendar.count_for_month(
                user_id, today.year, today.month
            ),
            habit_count=await self._habits.count_active(user_id),
            habits_checked_in_today=await self._habits.count_checked_in_on(user_id, today),
            journal_count=await self._journal.count(user_id),
            year=today.year,
            month=today.month,
        )


class GetCalendarMonthUseCase:
    """Load month grid counts and activities."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        calendar: CalendarActivityRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._calendar = calendar

    async def execute(
        self,
        access_token: str,
        year: int,
        month: int,
    ) -> CalendarMonthResult:
        """Build calendar month payload."""
        if month < 1 or month > 12:
            raise ValidationAppError("month must be between 1 and 12.")
        if year < 1970 or year > 2100:
            raise ValidationAppError("year is out of range.")

        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        activities = await self._calendar.list_for_month(user_id, year, month)
        counts: dict[date, int] = {}
        for activity in activities:
            day = activity.starts_at.astimezone(UTC).date()
            counts[day] = counts.get(day, 0) + 1

        days_in_month = monthrange(year, month)[1]
        days = [
            CalendarDayCount(
                date=date(year, month, day),
                activity_count=counts.get(date(year, month, day), 0),
            )
            for day in range(1, days_in_month + 1)
        ]
        return CalendarMonthResult(
            year=year,
            month=month,
            days=days,
            activities=[
                CalendarActivityResult(
                    id=a.id,
                    title=a.title,
                    notes=a.notes,
                    starts_at=a.starts_at,
                    ends_at=a.ends_at,
                )
                for a in sorted(activities, key=lambda item: item.starts_at)
            ],
        )


class CreateCalendarActivityUseCase:
    """Create a calendar activity."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        calendar: CalendarActivityRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._calendar = calendar

    async def execute(
        self,
        access_token: str,
        *,
        title: str,
        starts_at: datetime,
        notes: str | None,
        ends_at: datetime | None,
    ) -> CalendarActivityResult:
        """Validate and persist a new activity."""
        cleaned = title.strip()
        if not cleaned:
            raise ValidationAppError("title is required.")
        if ends_at is not None and ends_at < starts_at:
            raise ValidationAppError("ends_at must be after starts_at.")

        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        activity = await self._calendar.add(
            CalendarActivity(
                user_id=user_id,
                title=cleaned,
                notes=(notes.strip() if notes else None) or None,
                starts_at=starts_at,
                ends_at=ends_at,
                created_at=datetime.now(UTC),
            )
        )
        return CalendarActivityResult(
            id=activity.id,
            title=activity.title,
            notes=activity.notes,
            starts_at=activity.starts_at,
            ends_at=activity.ends_at,
        )


class UpdateCalendarActivityUseCase:
    """Update an existing calendar activity."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        calendar: CalendarActivityRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._calendar = calendar

    async def execute(
        self,
        access_token: str,
        activity_id: UUID,
        *,
        title: str | None,
        notes: str | None,
        starts_at: datetime | None,
        ends_at: datetime | None,
        clear_ends_at: bool,
        notes_provided: bool,
    ) -> CalendarActivityResult:
        """Apply partial updates to an activity."""
        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        existing = await self._calendar.get(user_id, activity_id)
        if existing is None:
            raise NotFoundError("Activity not found.")

        if title is not None:
            cleaned = title.strip()
            if not cleaned:
                raise ValidationAppError("title is required.")
            existing.title = cleaned
        if notes_provided:
            existing.notes = (notes.strip() if notes else None) or None
        if starts_at is not None:
            existing.starts_at = starts_at
        if clear_ends_at:
            existing.ends_at = None
        elif ends_at is not None:
            existing.ends_at = ends_at
        if existing.ends_at is not None and existing.ends_at < existing.starts_at:
            raise ValidationAppError("ends_at must be after starts_at.")

        updated = await self._calendar.update(existing)
        return CalendarActivityResult(
            id=updated.id,
            title=updated.title,
            notes=updated.notes,
            starts_at=updated.starts_at,
            ends_at=updated.ends_at,
        )


class DeleteCalendarActivityUseCase:
    """Delete a calendar activity."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        calendar: CalendarActivityRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._calendar = calendar

    async def execute(self, access_token: str, activity_id: UUID) -> None:
        """Remove the activity or raise NotFoundError."""
        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        deleted = await self._calendar.delete(user_id, activity_id)
        if not deleted:
            raise NotFoundError("Activity not found.")


class ListHabitsUseCase:
    """List habits with today's check-in state."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        habits: HabitRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._habits = habits

    async def execute(self, access_token: str) -> HabitsListResult:
        """Return active habits for the caller."""
        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        today = _today_utc()
        habits = await self._habits.list_active(user_id)
        results: list[HabitResult] = []
        for habit in habits:
            checked = await self._habits.is_checked_in(user_id, habit.id, today)
            results.append(
                HabitResult(
                    id=habit.id,
                    name=habit.name,
                    checked_in_today=checked,
                    created_at=habit.created_at,
                )
            )
        return HabitsListResult(habits=results)


class CreateHabitUseCase:
    """Create a habit."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        habits: HabitRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._habits = habits

    async def execute(self, access_token: str, name: str) -> HabitResult:
        """Persist a new habit."""
        cleaned = name.strip()
        if not cleaned:
            raise ValidationAppError("name is required.")
        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        habit = await self._habits.add(
            Habit(user_id=user_id, name=cleaned, created_at=datetime.now(UTC))
        )
        return HabitResult(
            id=habit.id,
            name=habit.name,
            checked_in_today=False,
            created_at=habit.created_at,
        )


class DeleteHabitUseCase:
    """Delete a habit."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        habits: HabitRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._habits = habits

    async def execute(self, access_token: str, habit_id: UUID) -> None:
        """Remove the habit or raise NotFoundError."""
        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        deleted = await self._habits.delete(user_id, habit_id)
        if not deleted:
            raise NotFoundError("Habit not found.")


class CheckInHabitUseCase:
    """Record today's habit check-in (idempotent)."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        habits: HabitRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._habits = habits

    async def execute(self, access_token: str, habit_id: UUID) -> None:
        """Check in for today."""
        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        habit = await self._habits.get(user_id, habit_id)
        if habit is None or not habit.active:
            raise NotFoundError("Habit not found.")
        await self._habits.check_in(user_id, habit_id, _today_utc())


class ListJournalEntriesUseCase:
    """List life-journal entries."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        journal: JournalEntryRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._journal = journal

    async def execute(self, access_token: str) -> JournalListResult:
        """Return journal entries newest-first."""
        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        entries = await self._journal.list_entries(user_id)
        return JournalListResult(
            entries=[
                JournalEntryResult(
                    id=entry.id,
                    title=entry.title,
                    body=entry.body,
                    entry_date=entry.entry_date,
                    updated_at=entry.updated_at,
                )
                for entry in entries
            ]
        )


class GetJournalEntryUseCase:
    """Load one journal entry."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        journal: JournalEntryRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._journal = journal

    async def execute(self, access_token: str, entry_id: UUID) -> JournalEntryResult:
        """Return the entry or raise NotFoundError."""
        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        entry = await self._journal.get(user_id, entry_id)
        if entry is None:
            raise NotFoundError("Journal entry not found.")
        return JournalEntryResult(
            id=entry.id,
            title=entry.title,
            body=entry.body,
            entry_date=entry.entry_date,
            updated_at=entry.updated_at,
        )


class CreateJournalEntryUseCase:
    """Create a journal entry."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        journal: JournalEntryRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._journal = journal

    async def execute(
        self,
        access_token: str,
        *,
        title: str,
        body: str,
        entry_date: date,
    ) -> JournalEntryResult:
        """Persist a new journal entry."""
        cleaned_title = title.strip()
        cleaned_body = body.strip()
        if not cleaned_title:
            raise ValidationAppError("title is required.")
        if not cleaned_body:
            raise ValidationAppError("body is required.")

        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        now = datetime.now(UTC)
        entry = await self._journal.add(
            JournalEntry(
                user_id=user_id,
                title=cleaned_title,
                body=cleaned_body,
                entry_date=entry_date,
                created_at=now,
                updated_at=now,
            )
        )
        return JournalEntryResult(
            id=entry.id,
            title=entry.title,
            body=entry.body,
            entry_date=entry.entry_date,
            updated_at=entry.updated_at,
        )


class UpdateJournalEntryUseCase:
    """Update a journal entry."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        journal: JournalEntryRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._journal = journal

    async def execute(
        self,
        access_token: str,
        entry_id: UUID,
        *,
        title: str | None,
        body: str | None,
        entry_date: date | None,
    ) -> JournalEntryResult:
        """Apply partial updates."""
        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        existing = await self._journal.get(user_id, entry_id)
        if existing is None:
            raise NotFoundError("Journal entry not found.")

        if title is not None:
            cleaned = title.strip()
            if not cleaned:
                raise ValidationAppError("title is required.")
            existing.title = cleaned
        if body is not None:
            cleaned_body = body.strip()
            if not cleaned_body:
                raise ValidationAppError("body is required.")
            existing.body = cleaned_body
        if entry_date is not None:
            existing.entry_date = entry_date
        existing.updated_at = datetime.now(UTC)

        updated = await self._journal.update(existing)
        return JournalEntryResult(
            id=updated.id,
            title=updated.title,
            body=updated.body,
            entry_date=updated.entry_date,
            updated_at=updated.updated_at,
        )


class DeleteJournalEntryUseCase:
    """Delete a journal entry."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        journal: JournalEntryRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._journal = journal

    async def execute(self, access_token: str, entry_id: UUID) -> None:
        """Remove the entry or raise NotFoundError."""
        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        deleted = await self._journal.delete(user_id, entry_id)
        if not deleted:
            raise NotFoundError("Journal entry not found.")
