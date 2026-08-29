"""Application DTOs for Progress features."""

from dataclasses import dataclass, field
from datetime import date, datetime
from uuid import UUID


@dataclass(slots=True, frozen=True)
class ProgressHubResult:
    """Summary counts for the Progress hub."""

    activity_count_month: int
    habit_count: int
    habits_checked_in_today: int
    journal_count: int
    year: int
    month: int


@dataclass(slots=True, frozen=True)
class CalendarDayCount:
    """Activity count for one calendar day."""

    date: date
    activity_count: int


@dataclass(slots=True, frozen=True)
class CalendarActivityResult:
    """Calendar activity for API responses."""

    id: UUID
    title: str
    notes: str | None
    starts_at: datetime
    ends_at: datetime | None


@dataclass(slots=True, frozen=True)
class CalendarMonthResult:
    """Month grid + activities."""

    year: int
    month: int
    days: list[CalendarDayCount]
    activities: list[CalendarActivityResult]


@dataclass(slots=True, frozen=True)
class HabitResult:
    """Habit row with today's check-in flag."""

    id: UUID
    name: str
    checked_in_today: bool
    created_at: datetime | None


@dataclass(slots=True, frozen=True)
class HabitsListResult:
    """Habits list payload."""

    habits: list[HabitResult] = field(default_factory=list)


@dataclass(slots=True, frozen=True)
class JournalEntryResult:
    """Journal entry payload."""

    id: UUID
    title: str
    body: str
    entry_date: date
    updated_at: datetime | None


@dataclass(slots=True, frozen=True)
class JournalListResult:
    """Journal list payload."""

    entries: list[JournalEntryResult] = field(default_factory=list)
