"""Application configuration loaded from environment variables."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the API and infrastructure adapters.

    Credentials and secrets must come from environment variables or a secret
    manager — never hard-code them in source.

    Attributes:
        app_name: Human-readable application name.
        app_env: Deployment environment label (development, staging, production).
        debug: Enables verbose error responses when True.
        api_prefix: URL prefix for versioned HTTP routes.
        host: Bind host for the ASGI server.
        port: Bind port for the ASGI server.
        database_url: Async SQLAlchemy URL (PostgreSQL / pgvector).
        llm_provider: LangChain LLM provider identifier.
        llm_model: Default chat model name.
        embedding_model: Default embedding model name.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "persistant"
    app_env: str = "development"
    debug: bool = False
    api_prefix: str = "/api/v1"
    host: str = "0.0.0.0"
    port: int = 8000
    database_url: str = "postgresql+asyncpg://localhost:5432/persistant"
    llm_provider: str = "openai"
    llm_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance.

    Returns:
        Settings: Application settings loaded from the environment.
    """
    return Settings()
