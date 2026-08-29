"""Document entity used by RAG / vector-store workflows."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4


@dataclass(slots=True)
class Document:
    """A content unit that can be embedded and stored in a vector database.

    Attributes:
        id: Stable document identifier.
        content: Raw text content.
        metadata: Opaque key/value metadata for filtering and provenance.
        created_at: Creation timestamp (UTC).
    """

    content: str
    metadata: dict[str, str] = field(default_factory=dict)
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
