"""Local filesystem avatar storage adapter."""

import re
from pathlib import Path
from uuid import UUID

from persistant.domain.exceptions import ValidationAppError

_SAFE_FILENAME = re.compile(
    r"^[0-9a-fA-F-]{36}\.(jpg|jpeg|png|webp)$",
    re.IGNORECASE,
)


class LocalAvatarStorage:
    """Store avatar images under a configured local directory.

    Args:
        storage_dir: Absolute or relative directory for avatar files.
        url_prefix: Public URL prefix (e.g. ``/api/v1/media/avatars``).
    """

    def __init__(self, storage_dir: str, url_prefix: str) -> None:
        self._dir = Path(storage_dir).resolve()
        self._url_prefix = url_prefix.rstrip("/")
        self._dir.mkdir(parents=True, exist_ok=True)

    async def save(self, user_id: UUID, content: bytes, extension: str) -> str:
        """Write avatar bytes, replace any prior file for the user, return URL."""
        ext = extension.lower().lstrip(".")
        if ext == "jpeg":
            ext = "jpg"
        if ext not in {"jpg", "png", "webp"}:
            raise ValidationAppError("Avatar must be JPEG, PNG, or WebP.")

        filename = f"{user_id}.{ext}"
        if not _SAFE_FILENAME.match(filename):
            raise ValidationAppError("Invalid avatar filename.")

        await self._delete_user_files(user_id)
        path = self._safe_path(filename)
        path.write_bytes(content)
        return f"{self._url_prefix}/{filename}"

    async def delete_by_url(self, avatar_url: str | None) -> None:
        """Delete the on-disk file for a stored avatar URL."""
        if not avatar_url:
            return
        filename = avatar_url.rsplit("/", 1)[-1]
        if not _SAFE_FILENAME.match(filename):
            return
        self._safe_path(filename).unlink(missing_ok=True)

    async def _delete_user_files(self, user_id: UUID) -> None:
        """Remove any avatar files belonging to the given user."""
        for path in self._dir.glob(f"{user_id}.*"):
            if _SAFE_FILENAME.match(path.name):
                path.unlink(missing_ok=True)

    def _safe_path(self, filename: str) -> Path:
        """Resolve a filename under the storage dir; reject path escape."""
        path = (self._dir / filename).resolve()
        if path.parent != self._dir:
            raise ValidationAppError("Invalid avatar path.")
        return path
