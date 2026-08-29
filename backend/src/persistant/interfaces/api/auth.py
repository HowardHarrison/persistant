"""Authentication HTTP routes (public signup/login + session endpoints)."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from persistant.application.dto.auth import LogInCommand, SignUpCommand
from persistant.application.use_cases.get_me import GetMeUseCase
from persistant.application.use_cases.log_in import LogInUseCase
from persistant.application.use_cases.log_out import LogOutUseCase
from persistant.application.use_cases.sign_up import SignUpUseCase
from persistant.interfaces.api.deps import (
    get_access_token,
    get_get_me_use_case,
    get_log_in_use_case,
    get_log_out_use_case,
    get_sign_up_use_case,
)
from persistant.interfaces.schemas.auth import (
    AuthTokenResponse,
    CurrentUserResponse,
    LogInRequest,
    SignUpRequest,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/signup",
    response_model=AuthTokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new account",
)
async def sign_up(
    body: SignUpRequest,
    use_case: Annotated[SignUpUseCase, Depends(get_sign_up_use_case)],
) -> AuthTokenResponse:
    """Create a user account and return a bearer session.

    Args:
        body: Sign-up payload.
        use_case: Injected sign-up use case.

    Returns:
        AuthTokenResponse: Access token and profile summary.
    """
    result = await use_case.execute(
        SignUpCommand(
            email=str(body.email),
            password=body.password,
            display_name=body.display_name,
        )
    )
    return AuthTokenResponse(
        access_token=result.access_token,
        token_type=result.token_type,
        display_name=result.display_name,
        expires_in=result.expires_in,
        user_id=result.user_id,
    )


@router.post(
    "/login",
    response_model=AuthTokenResponse,
    summary="Log in with email and password",
)
async def log_in(
    body: LogInRequest,
    use_case: Annotated[LogInUseCase, Depends(get_log_in_use_case)],
) -> AuthTokenResponse:
    """Authenticate and return a bearer session.

    Args:
        body: Log-in payload.
        use_case: Injected log-in use case.

    Returns:
        AuthTokenResponse: Access token and profile summary.
    """
    result = await use_case.execute(
        LogInCommand(email=str(body.email), password=body.password)
    )
    return AuthTokenResponse(
        access_token=result.access_token,
        token_type=result.token_type,
        display_name=result.display_name,
        expires_in=result.expires_in,
        user_id=result.user_id,
    )


@router.get(
    "/me",
    response_model=CurrentUserResponse,
    summary="Current authenticated user",
)
async def get_me(
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[GetMeUseCase, Depends(get_get_me_use_case)],
) -> CurrentUserResponse:
    """Return the profile for the caller.

    Args:
        access_token: Bearer token from the Authorization header.
        use_case: Injected get-me use case.

    Returns:
        CurrentUserResponse: Authenticated user profile.
    """
    result = await use_case.execute(access_token)
    return CurrentUserResponse(
        id=result.id,
        email=result.email,
        display_name=result.display_name,
    )


@router.delete(
    "/session",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Log out (revoke current session)",
)
async def log_out(
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[LogOutUseCase, Depends(get_log_out_use_case)],
) -> None:
    """Revoke the caller's current session.

    Args:
        access_token: Bearer token from the Authorization header.
        use_case: Injected log-out use case.
    """
    await use_case.execute(access_token)
