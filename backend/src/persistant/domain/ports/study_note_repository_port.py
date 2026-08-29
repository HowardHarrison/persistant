"""Port for study note persistence."""

from typing import Protocol
from uuid import UUID

from persistant.domain.entities.study_note import StudyNote


class StudyNoteRepositoryPort(Protocol):
    """Store and query structured study notes."""

    async def list_notes(self, user_id: UUID, query: str | None = None) -> list[StudyNote]:
        """List notes for a user, optionally filtered by ``query``."""
        ...

    async def get(self, user_id: UUID, note_id: UUID) -> StudyNote | None:
        """Fetch one note owned by the user."""
        ...

    async def add(self, note: StudyNote) -> StudyNote:
        """Persist a new note."""
        ...

    async def update(self, note: StudyNote) -> StudyNote:
        """Update an existing note."""
        ...

    async def delete(self, user_id: UUID, note_id: UUID) -> bool:
        """Delete a note; return True if removed."""
        ...
