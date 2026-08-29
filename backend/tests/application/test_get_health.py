"""GetHealthUseCase unit tests."""

from persistant.application.use_cases.get_health import GetHealthUseCase
from persistant.config import Settings


def test_get_health_use_case_returns_snapshot() -> None:
    """Use case should map settings into a HealthStatus DTO."""
    settings = Settings(app_name="demo", app_env="development")
    result = GetHealthUseCase(settings).execute()
    assert result.status == "ok"
    assert result.app_name == "demo"
    assert result.environment == "development"
    assert result.version
