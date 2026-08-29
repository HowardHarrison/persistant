"""In-memory Progress repositories for local MVP and tests (process lifetime)."""

from datetime import UTC, date, datetime
from uuid import UUID

from persistant.domain.entities.progress import CalendarActivity, Habit, JournalEntry
from persistant.domain.exceptions import NotFoundError


def _as_utc(value: datetime) -> datetime:
    """Normalize a datetime to UTC for month filtering."""
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


class InMemoryCalendarActivityRepository:
    """Thread-unsafe in-memory calendar activity store.

    Persists only for the process lifetime.
    """

    def __init__(self) -> None:
        self._by_id: dict[UUID, CalendarActivity] = {}

    async def list_for_month(
        self,
        user_id: UUID,
        year: int,
        month: int,
    ) -> list[CalendarActivity]:
        """List activities whose start falls in the given UTC month.

        Args:
            user_id: Owner user id.
            year: Calendar year (UTC).
            month: Calendar month 1–12 (UTC).

        Returns:
            Matching activities ordered by ``starts_at`` ascending.
        """
        items = [
            activity
            for activity in self._by_id.values()
            if activity.user_id == user_id
            and _as_utc(activity.starts_at).year == year
            and _as_utc(activity.starts_at).month == month
        ]
        items.sort(key=lambda a: _as_utc(a.starts_at))
        return items

    async def get(self, user_id: UUID, activity_id: UUID) -> CalendarActivity | None:
        """Fetch one activity owned by the user.

        Args:
            user_id: Owner user id.
            activity_id: Activity identifier.

        Returns:
            Activity if found and owned, otherwise None.
        """
        activity = self._by_id.get(activity_id)
        if activity is None or activity.user_id != user_id:
            return None
        return activity

    async def add(self, activity: CalendarActivity) -> CalendarActivity:
        """Persist a new activity.

        Args:
            activity: Activity entity to store.

        Returns:
            The stored activity.
        """
        self._by_id[activity.id] = activity
        return activity

    async def update(self, activity: CalendarActivity) -> CalendarActivity:
        """Update an existing activity.

        Args:
            activity: Activity entity with updated fields.

        Returns:
            The updated activity.

        Raises:
            NotFoundError: When the activity does not exist for this user.
        """
        existing = self._by_id.get(activity.id)
        if existing is None or existing.user_id != activity.user_id:
            raise NotFoundError("Calendar activity not found.")
        self._by_id[activity.id] = activity
        return activity

    async def delete(self, user_id: UUID, activity_id: UUID) -> bool:
        """Delete an activity; return True if removed.

        Args:
            user_id: Owner user id.
            activity_id: Activity identifier.

        Returns:
            True when a matching activity was removed.
        """
        activity = self._by_id.get(activity_id)
        if activity is None or activity.user_id != user_id:
            return False
        del self._by_id[activity_id]
        return True

    async def count_for_month(self, user_id: UUID, year: int, month: int) -> int:
        """Count activities in a UTC month.

        Args:
            user_id: Owner user id.
            year: Calendar year (UTC).
            month: Calendar month 1–12 (UTC).

        Returns:
            Number of matching activities.
        """
        return len(await self.list_for_month(user_id, year, month))


class InMemoryHabitRepository:
    """Thread-unsafe in-memory habit and check-in store.

    Persists only for the process lifetime. Delete removes the habit and its
    check-ins. Check-in is idempotent per ``(habit_id, day)``.
    """

    def __init__(self) -> None:
        self._by_id: dict[UUID, Habit] = {}
        # (habit_id, day) -> owning user_id
        self._checkins: dict[tuple[UUID, date], UUID] = {}

    async def list_active(self, user_id: UUID) -> list[Habit]:
        """List active habits for the user.

        Args:
            user_id: Owner user id.

        Returns:
            Active habits ordered by ``created_at`` then name.
        """
        items = [
            habit
            for habit in self._by_id.values()
            if habit.user_id == user_id and habit.active
        ]
        items.sort(
            key=lambda h: (
                h.created_at or datetime.min.replace(tzinfo=UTC),
                h.name.lower(),
            )
        )
        return items

    async def get(self, user_id: UUID, habit_id: UUID) -> Habit | None:
        """Fetch one habit owned by the user.

        Args:
            user_id: Owner user id.
            habit_id: Habit identifier.

        Returns:
            Habit if found and owned, otherwise None.
        """
        habit = self._by_id.get(habit_id)
        if habit is None or habit.user_id != user_id:
            return None
        return habit

    async def add(self, habit: Habit) -> Habit:
        """Persist a new habit.

        Args:
            habit: Habit entity to store.

        Returns:
            The stored habit.
        """
        self._by_id[habit.id] = habit
        return habit

    async def delete(self, user_id: UUID, habit_id: UUID) -> bool:
        """Remove a habit and all of its check-ins.

        Args:
            user_id: Owner user id.
            habit_id: Habit identifier.

        Returns:
            True when a matching habit was removed.
        """
        habit = self._by_id.get(habit_id)
        if habit is None or habit.user_id != user_id:
            return False
        del self._by_id[habit_id]
        for key in [k for k in self._checkins if k[0] == habit_id]:
            del self._checkins[key]
        return True

    async def count_active(self, user_id: UUID) -> int:
        """Count active habits.

        Args:
            user_id: Owner user id.

        Returns:
            Number of active habits for the user.
        """
        return len(await self.list_active(user_id))

    async def is_checked_in(self, user_id: UUID, habit_id: UUID, day: date) -> bool:
        """Whether the habit was checked in on ``day``.

        Args:
            user_id: Owner user id.
            habit_id: Habit identifier.
            day: Calendar day of the check-in.

        Returns:
            True when a check-in exists for this user/habit/day.
        """
        return self._checkins.get((habit_id, day)) == user_id

    async def check_in(self, user_id: UUID, habit_id: UUID, day: date) -> None:
        """Record a check-in (idempotent).

        Args:
            user_id: Owner user id.
            habit_id: Habit identifier.
            day: Calendar day of the check-in.

        Notes:
            No-ops when the habit is missing or not owned by ``user_id``.
            Re-checking the same day is a no-op.
        """
        habit = self._by_id.get(habit_id)
        if habit is None or habit.user_id != user_id:
            return
        key = (habit_id, day)
        if key in self._checkins:
            return
        self._checkins[key] = user_id

    async def count_checked_in_on(self, user_id: UUID, day: date) -> int:
        """Count habits checked in on ``day``.

        Args:
            user_id: Owner user id.
            day: Calendar day.

        Returns:
            Number of distinct habits checked in that day for the user.
        """
        return sum(
            1 for (habit_id, check_day), owner in self._checkins.items()
            if owner == user_id and check_day == day
        )


class InMemoryJournalEntryRepository:
    """Thread-unsafe in-memory journal entry store.

    Persists only for the process lifetime. List returns newest-first by
    ``entry_date`` then ``updated_at``.
    """

    def __init__(self) -> None:
        self._by_id: dict[UUID, JournalEntry] = {}

    async def list_entries(self, user_id: UUID) -> list[JournalEntry]:
        """List journal entries newest-first.

        Args:
            user_id: Owner user id.

        Returns:
            Entries sorted by ``entry_date`` desc, then ``updated_at`` desc.
        """
        items = [entry for entry in self._by_id.values() if entry.user_id == user_id]
        items.sort(
            key=lambda e: (
                e.entry_date,
                e.updated_at or datetime.min.replace(tzinfo=UTC),
            ),
            reverse=True,
        )
        return items

    async def get(self, user_id: UUID, entry_id: UUID) -> JournalEntry | None:
        """Fetch one entry owned by the user.

        Args:
            user_id: Owner user id.
            entry_id: Entry identifier.

        Returns:
            Entry if found and owned, otherwise None.
        """
        entry = self._by_id.get(entry_id)
        if entry is None or entry.user_id != user_id:
            return None
        return entry

    async def add(self, entry: JournalEntry) -> JournalEntry:
        """Persist a new entry.

        Args:
            entry: Journal entry to store.

        Returns:
            The stored entry.
        """
        self._by_id[entry.id] = entry
        return entry

    async def update(self, entry: JournalEntry) -> JournalEntry:
        """Update an existing entry.

        Args:
            entry: Journal entry with updated fields.

        Returns:
            The updated entry.

        Raises:
            NotFoundError: When the entry does not exist for this user.
        """
        existing = self._by_id.get(entry.id)
        if existing is None or existing.user_id != entry.user_id:
            raise NotFoundError("Journal entry not found.")
        self._by_id[entry.id] = entry
        return entry

    async def delete(self, user_id: UUID, entry_id: UUID) -> bool:
        """Delete an entry; return True if removed.

        Args:
            user_id: Owner user id.
            entry_id: Entry identifier.

        Returns:
            True when a matching entry was removed.
        """
        entry = self._by_id.get(entry_id)
        if entry is None or entry.user_id != user_id:
            return False
        del self._by_id[entry_id]
        return True

    async def count(self, user_id: UUID) -> int:
        """Count journal entries.

        Args:
            user_id: Owner user id.

        Returns:
            Number of entries for the user.
        """
        return sum(1 for entry in self._by_id.values() if entry.user_id == user_id)
