"""DTOs for study notes."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from uuid import UUID


@dataclass(slots=True, frozen=True)
class StudyNoteSummary:
    """List-row summary for a study note."""

    id: UUID
    title: str
    subject: str | None
    preview: str
    updated_at: datetime | None


@dataclass(slots=True, frozen=True)
class StudyNoteDetail:
    """Full study note payload."""

    id: UUID
    title: str
    subject: str | None
    blocks: list[dict[str, Any]]
    created_at: datetime | None
    updated_at: datetime | None


@dataclass(slots=True, frozen=True)
class StudyNoteListResult:
    """List payload."""

    notes: list[StudyNoteSummary] = field(default_factory=list)
