"""Health-check use case."""

from persistant import __version__
from persistant.application.dto.health import HealthStatus
from persistant.config import Settings


class GetHealthUseCase:
    """Build a health status snapshot from application settings.

    Args:
        settings: Injected application settings.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def execute(self) -> HealthStatus:
        """Return the current health status.

        Returns:
            HealthStatus: Snapshot of app name, environment, and version.
        """
        return HealthStatus(
            status="ok",
            app_name=self._settings.app_name,
            environment=self._settings.app_env,
            version=__version__,
        )
