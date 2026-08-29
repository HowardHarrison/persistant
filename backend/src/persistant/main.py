"""FastAPI application factory and ASGI entrypoint."""

import uvicorn
from fastapi import FastAPI

from persistant.config import Settings, get_settings
from persistant.interfaces.api.router import api_router


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application.

    Args:
        settings: Optional settings override (useful in tests).

    Returns:
        FastAPI: Configured application instance.
    """
    cfg = settings or get_settings()
    app = FastAPI(
        title=cfg.app_name,
        version="0.1.0",
        debug=cfg.debug,
    )
    app.state.settings = cfg
    app.include_router(api_router, prefix=cfg.api_prefix)
    return app


app = create_app()


def run() -> None:
    """Run the API with uvicorn using environment settings."""
    settings = get_settings()
    uvicorn.run(
        "persistant.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug and settings.app_env == "development",
    )


if __name__ == "__main__":
    run()
