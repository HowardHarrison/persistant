"""Health HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends

from persistant.application.use_cases.get_health import GetHealthUseCase
from persistant.interfaces.api.deps import get_health_use_case
from persistant.interfaces.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Application health check",
)
def health(
    use_case: Annotated[GetHealthUseCase, Depends(get_health_use_case)],
) -> HealthResponse:
    """Return service health for load balancers and local verification.

    Args:
        use_case: Injected health use case.

    Returns:
        HealthResponse: Current health payload.
    """
    result = use_case.execute()
    return HealthResponse(
        status=result.status,
        app_name=result.app_name,
        environment=result.environment,
        version=result.version,
    )
