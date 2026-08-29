"""Domain entity for structured study notes."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from uuid import UUID, uuid4


@dataclass(slots=True)
class StudyNote:
    """A study note with ordered content blocks.

    Attributes:
        user_id: Owning user.
        title: Note title.
        blocks: Ordered block dicts (heading, paragraph, bullets, code).
        id: Stable note id.
        subject: Optional subject/tag.
        created_at: Creation time.
        updated_at: Last update time.
    """

    user_id: UUID
    title: str
    blocks: list[dict[str, Any]]
    id: UUID = field(default_factory=uuid4)
    subject: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
