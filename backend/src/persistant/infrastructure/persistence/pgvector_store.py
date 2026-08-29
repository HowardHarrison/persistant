"""pgvector vector-store adapter stub.

Implement upsert/search with SQLAlchemy + pgvector once the database schema
and extension are available.
"""

from uuid import UUID

from persistant.domain.entities.document import Document
from persistant.domain.ports.vector_store_port import AbstractVectorStorePort


class PgVectorStoreAdapter(AbstractVectorStorePort):
    """PostgreSQL pgvector-backed ``VectorStorePort`` placeholder."""

    async def upsert(self, document: Document, embedding: list[float]) -> UUID:
        """Persist a document and embedding.

        Args:
            document: Domain document to store.
            embedding: Embedding vector for the document content.

        Returns:
            Document identifier.

        Raises:
            NotImplementedError: Until pgvector schema and queries exist.
        """
        raise NotImplementedError(
            "PgVectorStoreAdapter.upsert is not implemented yet. "
            f"document_id={document.id} embedding_dims={len(embedding)}"
        )

    async def similarity_search(
        self,
        query_embedding: list[float],
        *,
        limit: int = 5,
    ) -> list[Document]:
        """Search nearest documents by embedding similarity.

        Args:
            query_embedding: Query vector.
            limit: Maximum number of results.

        Returns:
            Ranked matching documents.

        Raises:
            NotImplementedError: Until pgvector similarity queries exist.
        """
        raise NotImplementedError(
            "PgVectorStoreAdapter.similarity_search is not implemented yet. "
            f"limit={limit} embedding_dims={len(query_embedding)}"
        )
