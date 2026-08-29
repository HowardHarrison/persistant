"""FastAPI application factory and ASGI entrypoint."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from persistant.application.use_cases.chat import LlmFactory
from persistant.config import Settings, get_settings
from persistant.interfaces.api.deps import app_lifespan, bootstrap_auth_state
from persistant.interfaces.api.errors import register_exception_handlers
from persistant.interfaces.api.router import api_router


def create_app(
    settings: Settings | None = None,
    *,
    llm_factory: LlmFactory | None = None,
) -> FastAPI:
    """Create and configure the FastAPI application.

    Args:
        settings: Optional settings override (useful in tests).
        llm_factory: Optional LLM factory override (tests; avoids real OpenAI).

    Returns:
        FastAPI: Configured application instance.
    """
    cfg = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        async with app_lifespan(app):
            yield

    app = FastAPI(
        title=cfg.app_name,
        version="0.1.0",
        debug=cfg.debug,
        lifespan=lifespan,
    )
    bootstrap_auth_state(app.state, settings=cfg, llm_factory=llm_factory)
    register_exception_handlers(app)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.cors_origin_list(),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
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
