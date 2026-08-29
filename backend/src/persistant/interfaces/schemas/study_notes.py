"""HTTP schemas for study notes."""

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field


class StudyNoteBlock(BaseModel):
    """One content block in a study note."""

    id: str | None = None
    type: Literal["heading", "paragraph", "bullets", "code"]
    text: str | None = None
    items: list[str] | None = None
    language: str | None = None


class StudyNoteSummaryResponse(BaseModel):
    """List row for a study note."""

    id: UUID
    title: str
    subject: str | None
    preview: str
    updated_at: datetime | None


class StudyNoteListResponse(BaseModel):
    """Study notes list."""

    notes: list[StudyNoteSummaryResponse]


class StudyNoteResponse(BaseModel):
    """Full study note."""

    id: UUID
    title: str
    subject: str | None
    blocks: list[dict[str, Any]]
    created_at: datetime | None
    updated_at: datetime | None


class CreateStudyNoteRequest(BaseModel):
    """Create study note body."""

    title: str = Field(..., min_length=1, max_length=200)
    subject: str | None = Field(None, max_length=120)
    blocks: list[StudyNoteBlock] = Field(default_factory=list)


class UpdateStudyNoteRequest(BaseModel):
    """Partial study note update."""

    title: str | None = Field(None, min_length=1, max_length=200)
    subject: str | None = Field(None, max_length=120)
    blocks: list[StudyNoteBlock] | None = None
