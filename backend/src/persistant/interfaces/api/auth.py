"""Authentication HTTP routes (public signup/login + session endpoints)."""

from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile, status

from persistant.application.dto.auth import (
    LogInCommand,
    SignUpCommand,
    UpdateProfileCommand,
    UploadAvatarCommand,
)
from persistant.application.use_cases.get_me import GetMeUseCase
from persistant.application.use_cases.log_in import LogInUseCase
from persistant.application.use_cases.log_out import LogOutUseCase
from persistant.application.use_cases.profile import (
    DeleteAvatarUseCase,
    UpdateProfileUseCase,
    UploadAvatarUseCase,
)
from persistant.application.use_cases.sign_up import SignUpUseCase
from persistant.interfaces.api.deps import (
    get_access_token,
    get_delete_avatar_use_case,
    get_get_me_use_case,
    get_log_in_use_case,
    get_log_out_use_case,
    get_sign_up_use_case,
    get_update_profile_use_case,
    get_upload_avatar_use_case,
)
from persistant.interfaces.schemas.auth import (
    AuthTokenResponse,
    CurrentUserResponse,
    LogInRequest,
    SignUpRequest,
    UpdateProfileRequest,
)

router = APIRouter(prefix="/auth", tags=["auth"])


def _current_user_response(result: object) -> CurrentUserResponse:
    """Map a CurrentUserResult-like object to the HTTP response schema."""
    return CurrentUserResponse(
        id=result.id,  # type: ignore[attr-defined]
        email=result.email,  # type: ignore[attr-defined]
        display_name=result.display_name,  # type: ignore[attr-defined]
        avatar_url=result.avatar_url,  # type: ignore[attr-defined]
    )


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
    return _current_user_response(result)


@router.patch(
    "/me",
    response_model=CurrentUserResponse,
    summary="Update display name",
)
async def update_me(
    body: UpdateProfileRequest,
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[UpdateProfileUseCase, Depends(get_update_profile_use_case)],
) -> CurrentUserResponse:
    """Update the caller's display name.

    Args:
        body: Profile fields (display_name only; email forbidden).
        access_token: Bearer token.
        use_case: Injected update-profile use case.

    Returns:
        CurrentUserResponse: Updated profile.
    """
    result = await use_case.execute(
        UpdateProfileCommand(
            access_token=access_token,
            display_name=body.display_name,
        )
    )
    return _current_user_response(result)


@router.post(
    "/me/avatar",
    response_model=CurrentUserResponse,
    summary="Upload profile avatar",
)
async def upload_avatar(
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[UploadAvatarUseCase, Depends(get_upload_avatar_use_case)],
    file: Annotated[UploadFile, File(description="JPEG, PNG, or WebP image (max 2 MB)")],
) -> CurrentUserResponse:
    """Upload a new avatar image (multipart field ``file``).

    Args:
        access_token: Bearer token.
        use_case: Injected upload-avatar use case.
        file: Uploaded image part named ``file``.

    Returns:
        CurrentUserResponse: Profile with updated avatar_url.
    """
    content = await file.read()
    result = await use_case.execute(
        UploadAvatarCommand(
            access_token=access_token,
            content=content,
            content_type=file.content_type,
            filename=file.filename,
        )
    )
    return _current_user_response(result)


@router.delete(
    "/me/avatar",
    response_model=CurrentUserResponse,
    summary="Remove profile avatar",
)
async def delete_avatar(
    access_token: Annotated[str, Depends(get_access_token)],
    use_case: Annotated[DeleteAvatarUseCase, Depends(get_delete_avatar_use_case)],
) -> CurrentUserResponse:
    """Delete the caller's avatar and clear avatar_url.

    Args:
        access_token: Bearer token.
        use_case: Injected delete-avatar use case.

    Returns:
        CurrentUserResponse: Profile with avatar_url null.
    """
    result = await use_case.execute(access_token)
    return _current_user_response(result)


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
