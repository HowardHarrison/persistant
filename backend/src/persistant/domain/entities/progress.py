"""Domain entities for Progress (calendar, habits, journal)."""

from dataclasses import dataclass, field
from datetime import date, datetime
from uuid import UUID, uuid4


@dataclass(slots=True)
class CalendarActivity:
    """A scheduled activity on the user's calendar."""

    user_id: UUID
    title: str
    starts_at: datetime
    id: UUID = field(default_factory=uuid4)
    notes: str | None = None
    ends_at: datetime | None = None
    created_at: datetime | None = None


@dataclass(slots=True)
class Habit:
    """A trackable daily habit."""

    user_id: UUID
    name: str
    id: UUID = field(default_factory=uuid4)
    active: bool = True
    created_at: datetime | None = None


@dataclass(slots=True)
class JournalEntry:
    """A life-journal entry (Progress Notes)."""

    user_id: UUID
    title: str
    body: str
    entry_date: date
    id: UUID = field(default_factory=uuid4)
    updated_at: datetime | None = None
    created_at: datetime | None = None
