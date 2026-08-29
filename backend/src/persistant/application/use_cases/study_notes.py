"""Study notes use cases."""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from persistant.application.dto.study_notes import (
    StudyNoteDetail,
    StudyNoteListResult,
    StudyNoteSummary,
)
from persistant.application.resolve_user import resolve_user_id
from persistant.application.study_note_helpers import normalize_blocks, note_preview
from persistant.domain.entities.study_note import StudyNote
from persistant.domain.exceptions import NotFoundError, ValidationAppError
from persistant.domain.ports.session_repository_port import SessionRepositoryPort
from persistant.domain.ports.study_note_repository_port import StudyNoteRepositoryPort
from persistant.domain.ports.user_repository_port import UserRepositoryPort


def _to_detail(note: StudyNote) -> StudyNoteDetail:
    return StudyNoteDetail(
        id=note.id,
        title=note.title,
        subject=note.subject,
        blocks=note.blocks,
        created_at=note.created_at,
        updated_at=note.updated_at,
    )


class ListStudyNotesUseCase:
    """List study notes with optional search."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        notes: StudyNoteRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._notes = notes

    async def execute(self, access_token: str, query: str | None = None) -> StudyNoteListResult:
        """Return note summaries for the caller."""
        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        notes = await self._notes.list_notes(user_id, query=query)
        return StudyNoteListResult(
            notes=[
                StudyNoteSummary(
                    id=note.id,
                    title=note.title,
                    subject=note.subject,
                    preview=note_preview(note.blocks),
                    updated_at=note.updated_at,
                )
                for note in notes
            ]
        )


class GetStudyNoteUseCase:
    """Load one study note."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        notes: StudyNoteRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._notes = notes

    async def execute(self, access_token: str, note_id: UUID) -> StudyNoteDetail:
        """Return the note or raise NotFoundError."""
        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        note = await self._notes.get(user_id, note_id)
        if note is None:
            raise NotFoundError("Study note not found.")
        return _to_detail(note)


class CreateStudyNoteUseCase:
    """Create a study note."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        notes: StudyNoteRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._notes = notes

    async def execute(
        self,
        access_token: str,
        *,
        title: str,
        subject: str | None,
        blocks: list[dict[str, Any]] | None,
    ) -> StudyNoteDetail:
        """Validate and persist a new note."""
        cleaned_title = title.strip()
        if not cleaned_title:
            raise ValidationAppError("title is required.")
        cleaned_subject = subject.strip() if subject and subject.strip() else None
        cleaned_blocks = normalize_blocks(blocks)

        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        now = datetime.now(UTC)
        note = await self._notes.add(
            StudyNote(
                user_id=user_id,
                title=cleaned_title,
                subject=cleaned_subject,
                blocks=cleaned_blocks,
                created_at=now,
                updated_at=now,
            )
        )
        return _to_detail(note)


class UpdateStudyNoteUseCase:
    """Update a study note."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        notes: StudyNoteRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._notes = notes

    async def execute(
        self,
        access_token: str,
        note_id: UUID,
        *,
        title: str | None,
        subject: str | None,
        blocks: list[dict[str, Any]] | None,
        subject_provided: bool,
        blocks_provided: bool,
    ) -> StudyNoteDetail:
        """Apply partial updates."""
        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        existing = await self._notes.get(user_id, note_id)
        if existing is None:
            raise NotFoundError("Study note not found.")

        if title is not None:
            cleaned = title.strip()
            if not cleaned:
                raise ValidationAppError("title is required.")
            existing.title = cleaned
        if subject_provided:
            existing.subject = subject.strip() if subject and subject.strip() else None
        if blocks_provided:
            existing.blocks = normalize_blocks(blocks)
        existing.updated_at = datetime.now(UTC)

        updated = await self._notes.update(existing)
        return _to_detail(updated)


class DeleteStudyNoteUseCase:
    """Delete a study note."""

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        notes: StudyNoteRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._notes = notes

    async def execute(self, access_token: str, note_id: UUID) -> None:
        """Remove the note or raise NotFoundError."""
        user_id = await resolve_user_id(
            access_token, users=self._users, sessions=self._sessions
        )
        deleted = await self._notes.delete(user_id, note_id)
        if not deleted:
            raise NotFoundError("Study note not found.")
