"""Helpers for validating and searching study-note blocks."""

from typing import Any
from uuid import uuid4

from persistant.domain.exceptions import ValidationAppError

ALLOWED_BLOCK_TYPES = frozenset({"heading", "paragraph", "bullets", "code"})


def normalize_blocks(raw_blocks: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    """Validate and normalize incoming blocks.

    Args:
        raw_blocks: Client-provided block list.

    Returns:
        Cleaned block dicts safe to store.

    Raises:
        ValidationAppError: When a block is invalid.
    """
    if raw_blocks is None:
        return []

    normalized: list[dict[str, Any]] = []
    for index, block in enumerate(raw_blocks):
        if not isinstance(block, dict):
            raise ValidationAppError(f"blocks[{index}] must be an object.")

        block_type = str(block.get("type", "")).strip().lower()
        if block_type not in ALLOWED_BLOCK_TYPES:
            raise ValidationAppError(
                f"blocks[{index}].type must be one of: heading, paragraph, bullets, code."
            )

        block_id = str(block.get("id") or uuid4())
        cleaned: dict[str, Any] = {"id": block_id, "type": block_type}

        if block_type in {"heading", "paragraph"}:
            text = str(block.get("text", "")).strip()
            if not text:
                raise ValidationAppError(f"blocks[{index}].text is required.")
            cleaned["text"] = text
        elif block_type == "bullets":
            items = block.get("items")
            if not isinstance(items, list) or not items:
                raise ValidationAppError(f"blocks[{index}].items must be a non-empty list.")
            cleaned_items = [str(item).strip() for item in items if str(item).strip()]
            if not cleaned_items:
                raise ValidationAppError(f"blocks[{index}].items must include text.")
            cleaned["items"] = cleaned_items
        else:  # code
            text = str(block.get("text", ""))
            if not text.strip():
                raise ValidationAppError(f"blocks[{index}].text is required.")
            cleaned["text"] = text
            language = block.get("language")
            if language is not None and str(language).strip():
                cleaned["language"] = str(language).strip()[:40]

        normalized.append(cleaned)
    return normalized


def block_search_blob(blocks: list[dict[str, Any]]) -> str:
    """Flatten block content for naive search matching."""
    parts: list[str] = []
    for block in blocks:
        if "text" in block and block["text"]:
            parts.append(str(block["text"]))
        if "items" in block and isinstance(block["items"], list):
            parts.extend(str(item) for item in block["items"])
        if "language" in block and block["language"]:
            parts.append(str(block["language"]))
    return " ".join(parts).lower()


def note_preview(blocks: list[dict[str, Any]], limit: int = 140) -> str:
    """Build a short plain-text preview from the first blocks."""
    blob = block_search_blob(blocks).strip()
    if not blob:
        return ""
    if len(blob) <= limit:
        return blob
    return f"{blob[: limit - 1]}…"


def note_matches_query(
    title: str,
    subject: str | None,
    blocks: list[dict[str, Any]],
    query: str,
) -> bool:
    """Return True when the note matches a case-insensitive query."""
    needle = query.strip().lower()
    if not needle:
        return True
    haystack = " ".join(
        [
            title.lower(),
            (subject or "").lower(),
            block_search_blob(blocks),
        ]
    )
    return needle in haystack
