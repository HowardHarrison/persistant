"""Profile update and avatar management use cases."""

from persistant.application.auth_helpers import hash_token, normalize_display_name
from persistant.application.dto.auth import (
    CurrentUserResult,
    UpdateProfileCommand,
    UploadAvatarCommand,
)
from persistant.domain.entities.user import User
from persistant.domain.exceptions import UnauthenticatedError, ValidationAppError
from persistant.domain.ports.avatar_storage_port import AvatarStoragePort
from persistant.domain.ports.session_repository_port import SessionRepositoryPort
from persistant.domain.ports.user_repository_port import UserRepositoryPort

MAX_AVATAR_BYTES = 2 * 1024 * 1024

_CONTENT_TYPE_TO_EXT: dict[str, str] = {
    "image/jpeg": "jpg",
    "image/jpg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
}

_EXT_FROM_FILENAME: dict[str, str] = {
    "jpg": "jpg",
    "jpeg": "jpg",
    "png": "png",
    "webp": "webp",
}


def _to_result(user: User) -> CurrentUserResult:
    """Map a user entity to the current-user DTO."""
    return CurrentUserResult(
        id=user.id,
        email=user.email,
        display_name=user.display_name,
        avatar_url=user.avatar_url,
    )


async def _resolve_user(
    access_token: str,
    *,
    users: UserRepositoryPort,
    sessions: SessionRepositoryPort,
) -> User:
    """Resolve the authenticated user entity from a bearer token."""
    if not access_token.strip():
        raise UnauthenticatedError("Authentication required.")

    session = await sessions.get_by_token_hash(hash_token(access_token))
    if session is None or session.is_expired():
        raise UnauthenticatedError("Invalid or expired session.")

    user = await users.get_by_id(session.user_id)
    if user is None:
        raise UnauthenticatedError("Invalid or expired session.")
    return user


def _detect_extension(
    content: bytes,
    content_type: str | None,
    filename: str | None,
) -> str:
    """Validate content-type, magic bytes, and optional filename; return extension.

    Raises:
        ValidationAppError: When the file is not an allowed image type.
    """
    if not content:
        raise ValidationAppError("Avatar file is empty.")

    declared = (content_type or "").split(";")[0].strip().lower()
    if declared not in _CONTENT_TYPE_TO_EXT:
        raise ValidationAppError("Avatar must be JPEG, PNG, or WebP.")

    magic_ext = _extension_from_magic(content)
    if magic_ext is None:
        raise ValidationAppError(
            "Avatar file content is not a valid JPEG, PNG, or WebP."
        )

    declared_ext = _CONTENT_TYPE_TO_EXT[declared]
    if magic_ext != declared_ext:
        raise ValidationAppError("Avatar content-type does not match file contents.")

    if filename and "." in filename:
        suffix = filename.rsplit(".", 1)[-1].lower()
        mapped = _EXT_FROM_FILENAME.get(suffix)
        if mapped is not None and mapped != magic_ext:
            raise ValidationAppError(
                "Avatar filename extension does not match file contents."
            )

    return magic_ext


def _extension_from_magic(content: bytes) -> str | None:
    """Return the image extension inferred from magic bytes, or None."""
    if content.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if len(content) >= 12 and content[0:4] == b"RIFF" and content[8:12] == b"WEBP":
        return "webp"
    return None


class UpdateProfileUseCase:
    """Update the authenticated user's display name.

    Args:
        users: User repository.
        sessions: Session repository.
    """

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
    ) -> None:
        self._users = users
        self._sessions = sessions

    async def execute(self, command: UpdateProfileCommand) -> CurrentUserResult:
        """Apply a display-name update.

        Args:
            command: Update payload with bearer token and new name.

        Returns:
            CurrentUserResult: Updated profile snapshot.
        """
        user = await _resolve_user(
            command.access_token,
            users=self._users,
            sessions=self._sessions,
        )
        user.display_name = normalize_display_name(command.display_name)
        updated = await self._users.update(user)
        return _to_result(updated)


class UploadAvatarUseCase:
    """Validate and store a new avatar image for the caller.

    Args:
        users: User repository.
        sessions: Session repository.
        avatars: Avatar storage adapter.
    """

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        avatars: AvatarStoragePort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._avatars = avatars

    async def execute(self, command: UploadAvatarCommand) -> CurrentUserResult:
        """Upload and attach an avatar.

        Args:
            command: Multipart file payload plus bearer token.

        Returns:
            CurrentUserResult: Profile with updated ``avatar_url``.
        """
        if len(command.content) > MAX_AVATAR_BYTES:
            raise ValidationAppError("Avatar must be 2 MB or smaller.")

        extension = _detect_extension(
            command.content,
            command.content_type,
            command.filename,
        )

        user = await _resolve_user(
            command.access_token,
            users=self._users,
            sessions=self._sessions,
        )
        avatar_url = await self._avatars.save(user.id, command.content, extension)
        user.avatar_url = avatar_url
        updated = await self._users.update(user)
        return _to_result(updated)


class DeleteAvatarUseCase:
    """Remove the caller's avatar file and clear ``avatar_url``.

    Args:
        users: User repository.
        sessions: Session repository.
        avatars: Avatar storage adapter.
    """

    def __init__(
        self,
        users: UserRepositoryPort,
        sessions: SessionRepositoryPort,
        avatars: AvatarStoragePort,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._avatars = avatars

    async def execute(self, access_token: str) -> CurrentUserResult:
        """Delete the avatar for the authenticated user.

        Args:
            access_token: Bearer token.

        Returns:
            CurrentUserResult: Profile with ``avatar_url`` set to null.
        """
        user = await _resolve_user(
            access_token,
            users=self._users,
            sessions=self._sessions,
        )
        await self._avatars.delete_by_url(user.avatar_url)
        user.avatar_url = None
        updated = await self._users.update(user)
        return _to_result(updated)
