"""PostgreSQL study note repository."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from persistant.application.study_note_helpers import note_matches_query
from persistant.domain.entities.study_note import StudyNote
from persistant.domain.exceptions import NotFoundError
from persistant.infrastructure.persistence.models import StudyNoteRow


class PostgresStudyNoteRepository:
    """Persist study notes in PostgreSQL (JSONB blocks)."""

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def list_notes(self, user_id: UUID, query: str | None = None) -> list[StudyNote]:
        """List notes for a user, optionally filtered in application layer."""
        async with self._session_factory() as session:
            result = await session.execute(
                select(StudyNoteRow)
                .where(StudyNoteRow.user_id == user_id)
                .order_by(StudyNoteRow.updated_at.desc())
            )
            rows = list(result.scalars().all())
            notes = [_to_entity(row) for row in rows]
            if query and query.strip():
                notes = [
                    note
                    for note in notes
                    if note_matches_query(note.title, note.subject, note.blocks, query)
                ]
            return notes

    async def get(self, user_id: UUID, note_id: UUID) -> StudyNote | None:
        """Fetch one note owned by the user."""
        async with self._session_factory() as session:
            row = await session.get(StudyNoteRow, note_id)
            if row is None or row.user_id != user_id:
                return None
            return _to_entity(row)

    async def add(self, note: StudyNote) -> StudyNote:
        """Persist a new note."""
        row = StudyNoteRow(
            id=note.id,
            user_id=note.user_id,
            title=note.title,
            subject=note.subject,
            blocks=note.blocks,
            created_at=note.created_at,
            updated_at=note.updated_at,
        )
        async with self._session_factory() as session:
            session.add(row)
            await session.commit()
            return note

    async def update(self, note: StudyNote) -> StudyNote:
        """Update an existing note."""
        async with self._session_factory() as session:
            row = await session.get(StudyNoteRow, note.id)
            if row is None or row.user_id != note.user_id:
                raise NotFoundError("Study note not found.")
            row.title = note.title
            row.subject = note.subject
            row.blocks = note.blocks
            row.updated_at = note.updated_at
            await session.commit()
            return note

    async def delete(self, user_id: UUID, note_id: UUID) -> bool:
        """Delete a note; return True if removed."""
        async with self._session_factory() as session:
            row = await session.get(StudyNoteRow, note_id)
            if row is None or row.user_id != user_id:
                return False
            await session.delete(row)
            await session.commit()
            return True


def _to_entity(row: StudyNoteRow) -> StudyNote:
    """Map ORM row to domain entity."""
    blocks = row.blocks if isinstance(row.blocks, list) else []
    return StudyNote(
        id=row.id,
        user_id=row.user_id,
        title=row.title,
        subject=row.subject,
        blocks=list(blocks),
        created_at=row.created_at,
        updated_at=row.updated_at,
    )
