"""Public media routes (avatars) with path-safe filename checks."""

import re
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import FileResponse

from persistant.config import Settings
from persistant.domain.exceptions import NotFoundError, ValidationAppError
from persistant.interfaces.api.deps import get_app_settings

router = APIRouter(prefix="/media", tags=["media"])

_SAFE_AVATAR_FILENAME = re.compile(
    r"^[0-9a-fA-F-]{36}\.(jpg|jpeg|png|webp)$",
    re.IGNORECASE,
)


@router.get(
    "/avatars/{filename}",
    summary="Serve a public avatar image",
    response_class=FileResponse,
)
async def get_avatar(
    filename: str,
    request: Request,
    settings: Annotated[Settings, Depends(get_app_settings)],
) -> FileResponse:
    """Return an avatar file from the configured storage directory.

    Args:
        filename: ``{user_id}.{ext}`` only.
        request: Incoming request (unused beyond deps).
        settings: Application settings with avatar storage dir.

    Returns:
        FileResponse: Image bytes.

    Raises:
        ValidationAppError: When the filename is unsafe.
        NotFoundError: When the file does not exist.
    """
    del request  # reserved for future logging / CDN headers
    if not _SAFE_AVATAR_FILENAME.match(filename):
        raise ValidationAppError("Invalid avatar filename.")

    root = Path(settings.avatar_storage_dir).resolve()
    path = (root / filename).resolve()
    if path.parent != root or not path.is_file():
        raise NotFoundError("Avatar not found.")

    media_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp",
    }
    media_type = media_types.get(path.suffix.lower(), "application/octet-stream")
    return FileResponse(path, media_type=media_type)
