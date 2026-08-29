"""FastAPI dependency providers bridging settings and use cases."""

from fastapi import Request

from persistant.application.use_cases.get_health import GetHealthUseCase
from persistant.config import Settings, get_settings


def get_app_settings(request: Request) -> Settings:
    """Resolve settings from the application state, with env fallback.

    Args:
        request: Current FastAPI request (provides ``app.state``).

    Returns:
        Settings: Active application settings.
    """
    settings = getattr(request.app.state, "settings", None)
    if isinstance(settings, Settings):
        return settings
    return get_settings()


def get_health_use_case(request: Request) -> GetHealthUseCase:
    """Construct the health-check use case.

    Args:
        request: Current FastAPI request.

    Returns:
        GetHealthUseCase: Ready-to-execute health use case.
    """
    return GetHealthUseCase(settings=get_app_settings(request))
