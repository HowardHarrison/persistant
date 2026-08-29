"""Study notes HTTP routes."""

from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from persistant.application.use_cases.study_notes import (
    CreateStudyNoteUseCase,
    DeleteStudyNoteUseCase,
    GetStudyNoteUseCase,
    ListStudyNotesUseCase,
    UpdateStudyNoteUseCase,
)
from persistant.interfaces.api.deps import (
    get_access_token,
    get_create_study_note_use_case,
    get_delete_study_note_use_case,
    get_get_study_note_use_case,
    get_list_study_notes_use_case,
    get_update_study_note_use_case,
)
from persistant.interfaces.schemas.study_notes import (
    CreateStudyNoteRequest,
    StudyNoteListResponse,
    StudyNoteResponse,
    StudyNoteSummaryResponse,
    UpdateStudyNoteRequest,
)

router = APIRouter(prefix="/study-notes", tags=["study-notes"])


def _detail_response(note) -> StudyNoteResponse:
    return StudyNoteResponse(
        id=note.id,
        title=note.title,
        subject=note.subject,
        blocks=note.blocks,
        created_at=note.created_at,
        updated_at=note.updated_at,
    )


def _blocks_as_dicts(blocks) -> list[dict[str, Any]]:
    return [block.model_dump(exclude_none=True) for block in blocks]


@router.get("", response_model=StudyNoteListResponse, summary="List study notes")
async def list_study_notes(
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[ListStudyNotesUseCase, Depends(get_list_study_notes_use_case)],
    q: Annotated[str | None, Query(max_length=200)] = None,
) -> StudyNoteListResponse:
    """List notes with optional text search."""
    result = await use_case.execute(access_token, query=q)
    return StudyNoteListResponse(
        notes=[
            StudyNoteSummaryResponse(
                id=note.id,
                title=note.title,
                subject=note.subject,
                preview=note.preview,
                updated_at=note.updated_at,
            )
            for note in result.notes
        ]
    )


@router.post(
    "",
    response_model=StudyNoteResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create study note",
)
async def create_study_note(
    body: CreateStudyNoteRequest,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[CreateStudyNoteUseCase, Depends(get_create_study_note_use_case)],
) -> StudyNoteResponse:
    """Create a structured study note."""
    result = await use_case.execute(
        access_token,
        title=body.title,
        subject=body.subject,
        blocks=_blocks_as_dicts(body.blocks),
    )
    return _detail_response(result)


@router.get("/{note_id}", response_model=StudyNoteResponse, summary="Get study note")
async def get_study_note(
    note_id: UUID,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[GetStudyNoteUseCase, Depends(get_get_study_note_use_case)],
) -> StudyNoteResponse:
    """Load one study note."""
    result = await use_case.execute(access_token, note_id)
    return _detail_response(result)


@router.patch("/{note_id}", response_model=StudyNoteResponse, summary="Update study note")
async def update_study_note(
    note_id: UUID,
    body: UpdateStudyNoteRequest,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[UpdateStudyNoteUseCase, Depends(get_update_study_note_use_case)],
) -> StudyNoteResponse:
    """Update title, subject, and/or blocks."""
    result = await use_case.execute(
        access_token,
        note_id,
        title=body.title,
        subject=body.subject,
        blocks=_blocks_as_dicts(body.blocks) if body.blocks is not None else None,
        subject_provided="subject" in body.model_fields_set,
        blocks_provided="blocks" in body.model_fields_set,
    )
    return _detail_response(result)


@router.delete(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Delete study note",
)
async def delete_study_note(
    note_id: UUID,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[DeleteStudyNoteUseCase, Depends(get_delete_study_note_use_case)],
) -> Response:
    """Delete a study note."""
    await use_case.execute(access_token, note_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
