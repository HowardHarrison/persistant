"""Shared pytest fixtures."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from persistant.config import Settings
from persistant.main import create_app


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    """Return test settings that do not require external services.

    Args:
        tmp_path: Pytest temporary directory for avatar files.

    Returns:
        Settings: Deterministic settings for unit/API tests.
    """
    return Settings(
        app_name="persistant-test",
        app_env="test",
        debug=True,
        api_prefix="/api/v1",
        bcrypt_rounds=4,
        session_ttl_seconds=3600,
        avatar_storage_dir=str(tmp_path / "avatars"),
    )


@pytest.fixture
def client(settings: Settings) -> TestClient:
    """Provide a FastAPI test client bound to test settings.

    Args:
        settings: Injected test settings.

    Yields:
        TestClient: Synchronous HTTP test client.
    """
    app = create_app(settings=settings)
    with TestClient(app) as test_client:
        yield test_client
