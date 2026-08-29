"""Dashboard HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends

from persistant.application.use_cases.get_dashboard import GetDashboardUseCase
from persistant.interfaces.api.deps import get_access_token, get_get_dashboard_use_case
from persistant.interfaces.schemas.dashboard import (
    ContinueItemResponse,
    DashboardResponse,
    HabitItemResponse,
    NoteItemResponse,
    PlanItemResponse,
)

router = APIRouter(tags=["dashboard"])


@router.get(
    "/dashboard",
    response_model=DashboardResponse,
    summary="Dashboard overview for the signed-in user",
)
async def get_dashboard(
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[GetDashboardUseCase, Depends(get_get_dashboard_use_case)],
) -> DashboardResponse:
    """Return overview metrics and lists for the dashboard UI.

    Args:
        access_token: Bearer token.
        use_case: Injected dashboard use case.

    Returns:
        DashboardResponse: Bound fields for the frontend.
    """
    result = await use_case.execute(access_token)
    continue_item = None
    if result.continue_item is not None:
        continue_item = ContinueItemResponse(
            title=result.continue_item.title,
            href=result.continue_item.href,
        )
    return DashboardResponse(
        display_name=result.display_name,
        streak_days=result.streak_days,
        xp=result.xp,
        continue_=continue_item,
        today_plan=[
            PlanItemResponse(id=item.id, title=item.title, done=item.done)
            for item in result.today_plan
        ],
        habits=[
            HabitItemResponse(id=item.id, name=item.name, completed=item.completed)
            for item in result.habits
        ],
        recent_notes=[
            NoteItemResponse(id=item.id, title=item.title, href=item.href)
            for item in result.recent_notes
        ],
    )
