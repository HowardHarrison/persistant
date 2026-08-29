"""FastAPI dependency providers bridging settings, stores, and use cases."""

from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from persistant.application.use_cases.get_health import GetHealthUseCase
from persistant.application.use_cases.get_me import GetMeUseCase
from persistant.application.use_cases.log_in import LogInUseCase
from persistant.application.use_cases.log_out import LogOutUseCase
from persistant.application.use_cases.sign_up import SignUpUseCase
from persistant.config import Settings, get_settings
from persistant.domain.exceptions import UnauthenticatedError
from persistant.domain.ports.password_hasher_port import PasswordHasherPort
from persistant.domain.ports.session_repository_port import SessionRepositoryPort
from persistant.domain.ports.user_repository_port import UserRepositoryPort
from persistant.infrastructure.persistence.memory_session_repository import (
    InMemorySessionRepository,
)
from persistant.infrastructure.persistence.memory_user_repository import (
    InMemoryUserRepository,
)
from persistant.infrastructure.security.bcrypt_password_hasher import (
    BcryptPasswordHasher,
)

_bearer_scheme = HTTPBearer(auto_error=False)


def get_app_settings(request: Request) -> Settings:
    """Resolve settings from application state, with env fallback.

    Args:
        request: Current FastAPI request.

    Returns:
        Settings: Active application settings.
    """
    settings = getattr(request.app.state, "settings", None)
    if isinstance(settings, Settings):
        return settings
    return get_settings()


def get_user_repository(request: Request) -> UserRepositoryPort:
    """Resolve the shared user repository from app state.

    Args:
        request: Current FastAPI request.

    Returns:
        UserRepositoryPort: Active user repository.
    """
    repo = getattr(request.app.state, "user_repository", None)
    if repo is None:
        raise RuntimeError("User repository is not configured on the application.")
    return repo  # type: ignore[no-any-return]


def get_session_repository(request: Request) -> SessionRepositoryPort:
    """Resolve the shared session repository from app state.

    Args:
        request: Current FastAPI request.

    Returns:
        SessionRepositoryPort: Active session repository.
    """
    repo = getattr(request.app.state, "session_repository", None)
    if repo is None:
        raise RuntimeError("Session repository is not configured on the application.")
    return repo  # type: ignore[no-any-return]


def get_password_hasher(request: Request) -> PasswordHasherPort:
    """Resolve the password hasher from app state.

    Args:
        request: Current FastAPI request.

    Returns:
        PasswordHasherPort: Active password hasher.
    """
    hasher = getattr(request.app.state, "password_hasher", None)
    if hasher is None:
        settings = get_app_settings(request)
        return BcryptPasswordHasher(rounds=settings.bcrypt_rounds)
    return hasher  # type: ignore[no-any-return]


def get_access_token(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(_bearer_scheme),
    ],
) -> str:
    """Extract the bearer access token from the Authorization header.

    Args:
        credentials: Parsed HTTP Bearer credentials, if present.

    Returns:
        str: Raw access token.

    Raises:
        UnauthenticatedError: When the Authorization header is missing/invalid.
    """
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthenticatedError("Authentication required.")
    token = credentials.credentials.strip()
    if not token:
        raise UnauthenticatedError("Authentication required.")
    return token


def get_health_use_case(request: Request) -> GetHealthUseCase:
    """Construct the health-check use case.

    Args:
        request: Current FastAPI request.

    Returns:
        GetHealthUseCase: Ready-to-execute health use case.
    """
    return GetHealthUseCase(settings=get_app_settings(request))


def get_sign_up_use_case(request: Request) -> SignUpUseCase:
    """Construct the sign-up use case.

    Args:
        request: Current FastAPI request.

    Returns:
        SignUpUseCase: Ready-to-execute sign-up use case.
    """
    settings = get_app_settings(request)
    return SignUpUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        password_hasher=get_password_hasher(request),
        session_ttl_seconds=settings.session_ttl_seconds,
    )


def get_log_in_use_case(request: Request) -> LogInUseCase:
    """Construct the log-in use case.

    Args:
        request: Current FastAPI request.

    Returns:
        LogInUseCase: Ready-to-execute log-in use case.
    """
    settings = get_app_settings(request)
    return LogInUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
        password_hasher=get_password_hasher(request),
        session_ttl_seconds=settings.session_ttl_seconds,
    )


def get_get_me_use_case(request: Request) -> GetMeUseCase:
    """Construct the get-me use case.

    Args:
        request: Current FastAPI request.

    Returns:
        GetMeUseCase: Ready-to-execute get-me use case.
    """
    return GetMeUseCase(
        users=get_user_repository(request),
        sessions=get_session_repository(request),
    )


def get_log_out_use_case(request: Request) -> LogOutUseCase:
    """Construct the log-out use case.

    Args:
        request: Current FastAPI request.

    Returns:
        LogOutUseCase: Ready-to-execute log-out use case.
    """
    return LogOutUseCase(sessions=get_session_repository(request))


def bootstrap_auth_state(
    app_state: object,
    *,
    settings: Settings,
    user_repository: UserRepositoryPort | None = None,
    session_repository: SessionRepositoryPort | None = None,
    password_hasher: PasswordHasherPort | None = None,
) -> None:
    """Attach shared auth adapters to ``app.state``.

    Args:
        app_state: FastAPI ``app.state`` object.
        settings: Application settings.
        user_repository: Optional override (tests).
        session_repository: Optional override (tests).
        password_hasher: Optional override (tests).
    """
    app_state.user_repository = user_repository or InMemoryUserRepository()
    app_state.session_repository = session_repository or InMemorySessionRepository()
    app_state.password_hasher = password_hasher or BcryptPasswordHasher(
        rounds=settings.bcrypt_rounds
    )
