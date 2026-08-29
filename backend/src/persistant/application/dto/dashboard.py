"""DTOs for the dashboard overview use case."""

from dataclasses import dataclass, field


@dataclass(slots=True, frozen=True)
class ContinueItem:
    """Primary continue-learning CTA.

    Attributes:
        title: Button / card title.
        href: In-app path (e.g. ``/study-notes``).
    """

    title: str
    href: str


@dataclass(slots=True, frozen=True)
class PlanItem:
    """A single item on today's plan.

    Attributes:
        id: Stable item id.
        title: Display title.
        done: Whether the item is completed.
    """

    id: str
    title: str
    done: bool


@dataclass(slots=True, frozen=True)
class HabitItem:
    """A habit tracked for today.

    Attributes:
        id: Stable habit id.
        name: Display name.
        completed: Whether completed today.
    """

    id: str
    name: str
    completed: bool


@dataclass(slots=True, frozen=True)
class NoteItem:
    """A recent study note summary.

    Attributes:
        id: Stable note id.
        title: Display title.
        href: In-app path to the note.
    """

    id: str
    title: str
    href: str


@dataclass(slots=True, frozen=True)
class DashboardResult:
    """Dashboard payload for the authenticated user.

    Attributes:
        display_name: User's display name.
        streak_days: Current learning streak.
        xp: Experience points total.
        continue_item: Optional continue CTA (``continue`` in JSON).
        today_plan: Today's plan items.
        habits: Habits for today.
        recent_notes: Recent notes list.
    """

    display_name: str
    streak_days: int = 0
    xp: int = 0
    continue_item: ContinueItem | None = None
    today_plan: list[PlanItem] = field(default_factory=list)
    habits: list[HabitItem] = field(default_factory=list)
    recent_notes: list[NoteItem] = field(default_factory=list)
