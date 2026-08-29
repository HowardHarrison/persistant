"""In-memory study note repository for tests / memory mode."""

from uuid import UUID

from persistant.application.study_note_helpers import note_matches_query
from persistant.domain.entities.study_note import StudyNote
from persistant.domain.exceptions import NotFoundError


class InMemoryStudyNoteRepository:
    """Process-lifetime study note store."""

    def __init__(self) -> None:
        self._by_id: dict[UUID, StudyNote] = {}

    async def list_notes(self, user_id: UUID, query: str | None = None) -> list[StudyNote]:
        """List notes for a user, optionally filtered."""
        notes = [note for note in self._by_id.values() if note.user_id == user_id]
        if query and query.strip():
            notes = [
                note
                for note in notes
                if note_matches_query(note.title, note.subject, note.blocks, query)
            ]
        notes.sort(key=lambda n: n.updated_at or n.created_at or n.id, reverse=True)
        return notes

    async def get(self, user_id: UUID, note_id: UUID) -> StudyNote | None:
        """Fetch one note owned by the user."""
        note = self._by_id.get(note_id)
        if note is None or note.user_id != user_id:
            return None
        return note

    async def add(self, note: StudyNote) -> StudyNote:
        """Persist a new note."""
        self._by_id[note.id] = note
        return note

    async def update(self, note: StudyNote) -> StudyNote:
        """Update an existing note."""
        existing = self._by_id.get(note.id)
        if existing is None or existing.user_id != note.user_id:
            raise NotFoundError("Study note not found.")
        self._by_id[note.id] = note
        return note

    async def delete(self, user_id: UUID, note_id: UUID) -> bool:
        """Delete a note; return True if removed."""
        existing = self._by_id.get(note_id)
        if existing is None or existing.user_id != user_id:
            return False
        del self._by_id[note_id]
        return True
