"""HTTP schemas for Progress features."""

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field


class ProgressHubResponse(BaseModel):
    """Progress hub summary."""

    activity_count_month: int
    habit_count: int
    habits_checked_in_today: int
    journal_count: int
    year: int
    month: int


class CalendarDayResponse(BaseModel):
    """One day in the month grid."""

    date: date
    activity_count: int


class CalendarActivityResponse(BaseModel):
    """Calendar activity."""

    id: UUID
    title: str
    notes: str | None
    starts_at: datetime
    ends_at: datetime | None


class CalendarMonthResponse(BaseModel):
    """Month grid + activities."""

    year: int
    month: int
    days: list[CalendarDayResponse]
    activities: list[CalendarActivityResponse]


class CreateCalendarActivityRequest(BaseModel):
    """Create activity body."""

    title: str = Field(..., min_length=1, max_length=200)
    notes: str | None = Field(None, max_length=4000)
    starts_at: datetime
    ends_at: datetime | None = None


class UpdateCalendarActivityRequest(BaseModel):
    """Partial update for an activity."""

    title: str | None = Field(None, min_length=1, max_length=200)
    notes: str | None = Field(None, max_length=4000)
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    clear_ends_at: bool = False


class HabitResponse(BaseModel):
    """Habit with today's check-in flag."""

    id: UUID
    name: str
    checked_in_today: bool
    created_at: datetime | None


class HabitsListResponse(BaseModel):
    """Habits list."""

    habits: list[HabitResponse]


class CreateHabitRequest(BaseModel):
    """Create habit body."""

    name: str = Field(..., min_length=1, max_length=120)


class JournalEntryResponse(BaseModel):
    """Journal entry."""

    id: UUID
    title: str
    body: str
    entry_date: date
    updated_at: datetime | None


class JournalListResponse(BaseModel):
    """Journal list."""

    entries: list[JournalEntryResponse]


class CreateJournalEntryRequest(BaseModel):
    """Create journal entry body."""

    title: str = Field(..., min_length=1, max_length=200)
    body: str = Field(..., min_length=1, max_length=20000)
    entry_date: date


class UpdateJournalEntryRequest(BaseModel):
    """Partial journal update."""

    title: str | None = Field(None, min_length=1, max_length=200)
    body: str | None = Field(None, min_length=1, max_length=20000)
    entry_date: date | None = None
