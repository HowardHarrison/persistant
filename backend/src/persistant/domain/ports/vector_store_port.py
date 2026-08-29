"""Port for vector store persistence and similarity search."""

from abc import ABC, abstractmethod
from typing import Protocol
from uuid import UUID

from persistant.domain.entities.document import Document


class VectorStorePort(Protocol):
    """Contract for pgvector (or other) vector database adapters."""

    async def upsert(self, document: Document, embedding: list[float]) -> UUID:
        """Insert or update a document with its embedding.

        Args:
            document: Domain document to persist.
            embedding: Embedding vector aligned with the configured model.

        Returns:
            Persisted document identifier.
        """
        ...

    async def similarity_search(
        self,
        query_embedding: list[float],
        *,
        limit: int = 5,
    ) -> list[Document]:
        """Return documents nearest to the query embedding.

        Args:
            query_embedding: Query vector.
            limit: Maximum number of results.

        Returns:
            Ranked list of matching documents.
        """
        ...


class AbstractVectorStorePort(ABC):
    """Abstract base alternative for explicit subclass adapters."""

    @abstractmethod
    async def upsert(self, document: Document, embedding: list[float]) -> UUID:
        """Insert or update a document with its embedding."""

    @abstractmethod
    async def similarity_search(
        self,
        query_embedding: list[float],
        *,
        limit: int = 5,
    ) -> list[Document]:
        """Return documents nearest to the query embedding."""
