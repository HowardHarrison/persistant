"""HTTP schemas for the dashboard overview."""

from pydantic import BaseModel, Field


class ContinueItemResponse(BaseModel):
    """Continue-learning CTA."""

    title: str
    href: str


class PlanItemResponse(BaseModel):
    """Today's plan row."""

    id: str
    title: str
    done: bool


class HabitItemResponse(BaseModel):
    """Habit row for today."""

    id: str
    name: str
    completed: bool


class NoteItemResponse(BaseModel):
    """Recent note summary."""

    id: str
    title: str
    href: str


class DashboardResponse(BaseModel):
    """Authenticated dashboard overview payload."""

    display_name: str = Field(..., description="User display name")
    streak_days: int = Field(..., ge=0, description="Current streak in days")
    xp: int = Field(..., ge=0, description="Experience points")
    continue_: ContinueItemResponse | None = Field(
        None,
        alias="continue",
        description="Primary continue CTA, if any",
    )
    today_plan: list[PlanItemResponse] = Field(default_factory=list)
    habits: list[HabitItemResponse] = Field(default_factory=list)
    recent_notes: list[NoteItemResponse] = Field(default_factory=list)

    model_config = {"populate_by_name": True}
