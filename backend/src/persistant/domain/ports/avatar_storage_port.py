"""Port for storing and deleting user avatar image files."""

from typing import Protocol
from uuid import UUID


class AvatarStoragePort(Protocol):
    """Filesystem (or object-storage) adapter for avatar binaries."""

    async def save(self, user_id: UUID, content: bytes, extension: str) -> str:
        """Write avatar bytes and return the public URL path.

        Args:
            user_id: Owner user id (used in the filename).
            content: Raw image bytes.
            extension: File extension without dot (``jpg``, ``png``, ``webp``).

        Returns:
            Public path such as ``/api/v1/media/avatars/{user_id}.jpg``.
        """
        ...

    async def delete_by_url(self, avatar_url: str | None) -> None:
        """Remove the file referenced by a stored avatar URL, if any.

        Args:
            avatar_url: Stored public path, or None (no-op).
        """
        ...
