"""LangChain-backed embedding adapter stub for future pgvector pipelines."""

from persistant.config import Settings
from persistant.domain.ports.embedding_port import AbstractEmbeddingPort


class LangChainEmbeddingAdapter(AbstractEmbeddingPort):
    """Adapter that will wrap LangChain embedding models.

    Args:
        settings: Application settings containing embedding model config.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """Embed texts via LangChain.

        Args:
            texts: Input strings to embed.

        Returns:
            One embedding vector per input text.

        Raises:
            NotImplementedError: Until a concrete embedding model is wired.
        """
        raise NotImplementedError(
            "LangChain embedding adapter is not configured yet. "
            f"Planned model={self._settings.embedding_model!r}."
        )
