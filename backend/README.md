# Persistant Backend

Python AI API built with **Clean Architecture**, ready for **LangChain** and **pgvector**.

## Architecture

| Layer | Path | Responsibility |
|-------|------|----------------|
| Domain | `src/persistant/domain` | Entities and ports (no FastAPI/LangChain) |
| Application | `src/persistant/application` | Use cases and DTOs |
| Infrastructure | `src/persistant/infrastructure` | LangChain, SQLAlchemy, pgvector adapters |
| Interfaces | `src/persistant/interfaces` | FastAPI routes and HTTP schemas |

Dependency rule: **interfaces → application → domain ← infrastructure**.

## Prerequisites

- Python **3.12+**
- [uv](https://docs.astral.sh/uv/) (recommended)
- PostgreSQL with **pgvector** (optional until vector features are enabled)

## Setup

```bash
cd backend
uv sync --extra dev
cp .env.example .env
# Edit .env — never commit real secrets
```

## Run

```bash
uv run persistant
# or
uv run uvicorn persistant.main:app --reload --host 0.0.0.0 --port 8000
```

Health check: `GET http://localhost:8000/api/v1/health`

OpenAPI docs: `http://localhost:8000/docs`

## Test / lint

```bash
uv run pytest
uv run ruff check src tests
```

## Environment variables

See `.env.example`. Important keys:

| Variable | Purpose |
|----------|---------|
| `DATABASE_URL` | Async SQLAlchemy URL (`postgresql+asyncpg://...`) |
| `LLM_PROVIDER` / `LLM_MODEL` | LangChain chat model (wired later) |
| `EMBEDDING_MODEL` | Embedding model for RAG (wired later) |
| `OPENAI_API_KEY` / etc. | Provider secrets — set in `.env` only |

## Next steps

1. Provision PostgreSQL + enable `pgvector`
2. Implement `PgVectorStoreAdapter` and migrations
3. Wire `LangChainLlmAdapter` / `LangChainEmbeddingAdapter`
4. Expose chat/RAG HTTP routes using `ChatUseCase`
