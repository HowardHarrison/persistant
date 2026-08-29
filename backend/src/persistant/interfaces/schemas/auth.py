"""HTTP schemas for authentication endpoints."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class SignUpRequest(BaseModel):
    """Body for ``POST /auth/signup``.

    Attributes:
        email: Unique account email.
        password: Plaintext password (8–128 characters).
        display_name: Public display name (1–80 characters).
    """

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    display_name: str = Field(..., min_length=1, max_length=80)


class LogInRequest(BaseModel):
    """Body for ``POST /auth/login``.

    Attributes:
        email: Account email.
        password: Plaintext password.
    """

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class UpdateProfileRequest(BaseModel):
    """Body for ``PATCH /auth/me``.

    Only ``display_name`` is accepted. Extra fields (e.g. ``email``) are rejected.

    Attributes:
        display_name: New public display name (1–80 characters).
    """

    model_config = ConfigDict(extra="forbid")

    display_name: str = Field(..., min_length=1, max_length=80)


class AuthTokenResponse(BaseModel):
    """Bearer token response after sign-up or log-in.

    Attributes:
        access_token: Opaque session token.
        token_type: Always ``bearer``.
        display_name: Authenticated user's display name.
        expires_in: Seconds until expiry.
        user_id: Authenticated user id.
    """

    access_token: str
    token_type: str = "bearer"
    display_name: str
    expires_in: int
    user_id: UUID


class CurrentUserResponse(BaseModel):
    """Authenticated user profile.

    Attributes:
        id: User id.
        email: Account email.
        display_name: Public display name.
        avatar_url: Public avatar API path, or null.
    """

    id: UUID
    email: EmailStr
    display_name: str
    avatar_url: str | None = None


class ErrorBody(BaseModel):
    """Nested error payload matching the frontend ``ApiError`` parser.

    Attributes:
        code: Stable machine-readable code.
        message: Human-readable message.
    """

    code: str
    message: str


class ErrorResponse(BaseModel):
    """Standard error envelope.

    Attributes:
        error: Nested error body.
    """

    error: ErrorBody
