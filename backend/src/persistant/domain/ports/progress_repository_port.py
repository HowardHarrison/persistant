"""Ports for Progress persistence."""

from datetime import date
from typing import Protocol
from uuid import UUID

from persistant.domain.entities.progress import CalendarActivity, Habit, JournalEntry


class CalendarActivityRepositoryPort(Protocol):
    """Calendar activity storage."""

    async def list_for_month(
        self,
        user_id: UUID,
        year: int,
        month: int,
    ) -> list[CalendarActivity]:
        """List activities whose start falls in the given month."""
        ...

    async def get(self, user_id: UUID, activity_id: UUID) -> CalendarActivity | None:
        """Fetch one activity owned by the user."""
        ...

    async def add(self, activity: CalendarActivity) -> CalendarActivity:
        """Persist a new activity."""
        ...

    async def update(self, activity: CalendarActivity) -> CalendarActivity:
        """Update an existing activity."""
        ...

    async def delete(self, user_id: UUID, activity_id: UUID) -> bool:
        """Delete an activity; return True if removed."""
        ...

    async def count_for_month(self, user_id: UUID, year: int, month: int) -> int:
        """Count activities in a month."""
        ...


class HabitRepositoryPort(Protocol):
    """Habit and check-in storage."""

    async def list_active(self, user_id: UUID) -> list[Habit]:
        """List active habits for the user."""
        ...

    async def get(self, user_id: UUID, habit_id: UUID) -> Habit | None:
        """Fetch one habit owned by the user."""
        ...

    async def add(self, habit: Habit) -> Habit:
        """Persist a new habit."""
        ...

    async def delete(self, user_id: UUID, habit_id: UUID) -> bool:
        """Soft-delete or remove a habit; return True if removed."""
        ...

    async def count_active(self, user_id: UUID) -> int:
        """Count active habits."""
        ...

    async def is_checked_in(self, user_id: UUID, habit_id: UUID, day: date) -> bool:
        """Whether the habit was checked in on ``day``."""
        ...

    async def check_in(self, user_id: UUID, habit_id: UUID, day: date) -> None:
        """Record a check-in (idempotent)."""
        ...

    async def count_checked_in_on(self, user_id: UUID, day: date) -> int:
        """Count habits checked in on ``day``."""
        ...


class JournalEntryRepositoryPort(Protocol):
    """Life journal storage."""

    async def list_entries(self, user_id: UUID) -> list[JournalEntry]:
        """List journal entries newest-first."""
        ...

    async def get(self, user_id: UUID, entry_id: UUID) -> JournalEntry | None:
        """Fetch one entry owned by the user."""
        ...

    async def add(self, entry: JournalEntry) -> JournalEntry:
        """Persist a new entry."""
        ...

    async def update(self, entry: JournalEntry) -> JournalEntry:
        """Update an existing entry."""
        ...

    async def delete(self, user_id: UUID, entry_id: UUID) -> bool:
        """Delete an entry; return True if removed."""
        ...

    async def count(self, user_id: UUID) -> int:
        """Count journal entries."""
        ...
