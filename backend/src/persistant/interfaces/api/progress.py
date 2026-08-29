"""Progress HTTP routes (hub, calendar, habits, journal)."""

from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from persistant.application.use_cases.progress import (
    CheckInHabitUseCase,
    CreateCalendarActivityUseCase,
    CreateHabitUseCase,
    CreateJournalEntryUseCase,
    DeleteCalendarActivityUseCase,
    DeleteHabitUseCase,
    DeleteJournalEntryUseCase,
    GetCalendarMonthUseCase,
    GetJournalEntryUseCase,
    GetProgressHubUseCase,
    ListHabitsUseCase,
    ListJournalEntriesUseCase,
    UpdateCalendarActivityUseCase,
    UpdateJournalEntryUseCase,
)
from persistant.interfaces.api.deps import (
    get_access_token,
    get_check_in_habit_use_case,
    get_create_calendar_activity_use_case,
    get_create_habit_use_case,
    get_create_journal_entry_use_case,
    get_delete_calendar_activity_use_case,
    get_delete_habit_use_case,
    get_delete_journal_entry_use_case,
    get_get_calendar_month_use_case,
    get_get_journal_entry_use_case,
    get_get_progress_hub_use_case,
    get_list_habits_use_case,
    get_list_journal_entries_use_case,
    get_update_calendar_activity_use_case,
    get_update_journal_entry_use_case,
)
from persistant.interfaces.schemas.progress import (
    CalendarActivityResponse,
    CalendarDayResponse,
    CalendarMonthResponse,
    CreateCalendarActivityRequest,
    CreateHabitRequest,
    CreateJournalEntryRequest,
    HabitResponse,
    HabitsListResponse,
    JournalEntryResponse,
    JournalListResponse,
    ProgressHubResponse,
    UpdateCalendarActivityRequest,
    UpdateJournalEntryRequest,
)

router = APIRouter(prefix="/progress", tags=["progress"])


def _activity_response(item) -> CalendarActivityResponse:
    return CalendarActivityResponse(
        id=item.id,
        title=item.title,
        notes=item.notes,
        starts_at=item.starts_at,
        ends_at=item.ends_at,
    )


@router.get("", response_model=ProgressHubResponse, summary="Progress hub summary")
async def get_progress_hub(
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[GetProgressHubUseCase, Depends(get_get_progress_hub_use_case)],
) -> ProgressHubResponse:
    """Return summary counts for the Progress hub."""
    result = await use_case.execute(access_token)
    return ProgressHubResponse(
        activity_count_month=result.activity_count_month,
        habit_count=result.habit_count,
        habits_checked_in_today=result.habits_checked_in_today,
        journal_count=result.journal_count,
        year=result.year,
        month=result.month,
    )


@router.get(
    "/calendar",
    response_model=CalendarMonthResponse,
    summary="Calendar month grid and activities",
)
async def get_calendar_month(
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[GetCalendarMonthUseCase, Depends(get_get_calendar_month_use_case)],
    year: Annotated[int | None, Query(ge=1970, le=2100)] = None,
    month: Annotated[int | None, Query(ge=1, le=12)] = None,
) -> CalendarMonthResponse:
    """Return days + activities for a month (defaults to current UTC month)."""
    now = datetime.now(UTC)
    result = await use_case.execute(
        access_token,
        year=year or now.year,
        month=month or now.month,
    )
    return CalendarMonthResponse(
        year=result.year,
        month=result.month,
        days=[
            CalendarDayResponse(date=day.date, activity_count=day.activity_count)
            for day in result.days
        ],
        activities=[_activity_response(item) for item in result.activities],
    )


@router.post(
    "/calendar/activities",
    response_model=CalendarActivityResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create calendar activity",
)
async def create_calendar_activity(
    body: CreateCalendarActivityRequest,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[
        CreateCalendarActivityUseCase,
        Depends(get_create_calendar_activity_use_case),
    ],
) -> CalendarActivityResponse:
    """Create a new calendar activity."""
    result = await use_case.execute(
        access_token,
        title=body.title,
        starts_at=body.starts_at,
        notes=body.notes,
        ends_at=body.ends_at,
    )
    return _activity_response(result)


@router.patch(
    "/calendar/activities/{activity_id}",
    response_model=CalendarActivityResponse,
    summary="Update calendar activity",
)
async def update_calendar_activity(
    activity_id: UUID,
    body: UpdateCalendarActivityRequest,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[
        UpdateCalendarActivityUseCase,
        Depends(get_update_calendar_activity_use_case),
    ],
) -> CalendarActivityResponse:
    """Partially update a calendar activity."""
    result = await use_case.execute(
        access_token,
        activity_id,
        title=body.title,
        notes=body.notes,
        starts_at=body.starts_at,
        ends_at=body.ends_at,
        clear_ends_at=body.clear_ends_at,
        notes_provided="notes" in body.model_fields_set,
    )
    return _activity_response(result)


@router.delete(
    "/calendar/activities/{activity_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Delete calendar activity",
)
async def delete_calendar_activity(
    activity_id: UUID,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[
        DeleteCalendarActivityUseCase,
        Depends(get_delete_calendar_activity_use_case),
    ],
) -> Response:
    """Delete a calendar activity."""
    await use_case.execute(access_token, activity_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/habits", response_model=HabitsListResponse, summary="List habits")
async def list_habits(
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[ListHabitsUseCase, Depends(get_list_habits_use_case)],
) -> HabitsListResponse:
    """List active habits with today's check-in flags."""
    result = await use_case.execute(access_token)
    return HabitsListResponse(
        habits=[
            HabitResponse(
                id=habit.id,
                name=habit.name,
                checked_in_today=habit.checked_in_today,
                created_at=habit.created_at,
            )
            for habit in result.habits
        ]
    )


@router.post(
    "/habits",
    response_model=HabitResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create habit",
)
async def create_habit(
    body: CreateHabitRequest,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[CreateHabitUseCase, Depends(get_create_habit_use_case)],
) -> HabitResponse:
    """Create a habit."""
    result = await use_case.execute(access_token, body.name)
    return HabitResponse(
        id=result.id,
        name=result.name,
        checked_in_today=result.checked_in_today,
        created_at=result.created_at,
    )


@router.delete(
    "/habits/{habit_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Delete habit",
)
async def delete_habit(
    habit_id: UUID,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[DeleteHabitUseCase, Depends(get_delete_habit_use_case)],
) -> Response:
    """Delete a habit."""
    await use_case.execute(access_token, habit_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/habits/{habit_id}/check-in",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Check in habit for today",
)
async def check_in_habit(
    habit_id: UUID,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[CheckInHabitUseCase, Depends(get_check_in_habit_use_case)],
) -> Response:
    """Record today's check-in (idempotent)."""
    await use_case.execute(access_token, habit_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/journal", response_model=JournalListResponse, summary="List journal entries")
async def list_journal(
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[
        ListJournalEntriesUseCase,
        Depends(get_list_journal_entries_use_case),
    ],
) -> JournalListResponse:
    """List life-journal entries (Progress Notes)."""
    result = await use_case.execute(access_token)
    return JournalListResponse(
        entries=[
            JournalEntryResponse(
                id=entry.id,
                title=entry.title,
                body=entry.body,
                entry_date=entry.entry_date,
                updated_at=entry.updated_at,
            )
            for entry in result.entries
        ]
    )


@router.post(
    "/journal",
    response_model=JournalEntryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create journal entry",
)
async def create_journal(
    body: CreateJournalEntryRequest,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[
        CreateJournalEntryUseCase,
        Depends(get_create_journal_entry_use_case),
    ],
) -> JournalEntryResponse:
    """Create a life-journal entry."""
    result = await use_case.execute(
        access_token,
        title=body.title,
        body=body.body,
        entry_date=body.entry_date,
    )
    return JournalEntryResponse(
        id=result.id,
        title=result.title,
        body=result.body,
        entry_date=result.entry_date,
        updated_at=result.updated_at,
    )


@router.get(
    "/journal/{entry_id}",
    response_model=JournalEntryResponse,
    summary="Get journal entry",
)
async def get_journal(
    entry_id: UUID,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[GetJournalEntryUseCase, Depends(get_get_journal_entry_use_case)],
) -> JournalEntryResponse:
    """Load one journal entry."""
    result = await use_case.execute(access_token, entry_id)
    return JournalEntryResponse(
        id=result.id,
        title=result.title,
        body=result.body,
        entry_date=result.entry_date,
        updated_at=result.updated_at,
    )


@router.patch(
    "/journal/{entry_id}",
    response_model=JournalEntryResponse,
    summary="Update journal entry",
)
async def update_journal(
    entry_id: UUID,
    body: UpdateJournalEntryRequest,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[
        UpdateJournalEntryUseCase,
        Depends(get_update_journal_entry_use_case),
    ],
) -> JournalEntryResponse:
    """Update a journal entry."""
    result = await use_case.execute(
        access_token,
        entry_id,
        title=body.title,
        body=body.body,
        entry_date=body.entry_date,
    )
    return JournalEntryResponse(
        id=result.id,
        title=result.title,
        body=result.body,
        entry_date=result.entry_date,
        updated_at=result.updated_at,
    )


@router.delete(
    "/journal/{entry_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Delete journal entry",
)
async def delete_journal(
    entry_id: UUID,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[
        DeleteJournalEntryUseCase,
        Depends(get_delete_journal_entry_use_case),
    ],
) -> Response:
    """Delete a journal entry."""
    await use_case.execute(access_token, entry_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
