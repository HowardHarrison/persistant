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
| `SESSION_TTL_SECONDS` | Auth session lifetime (default 86400) |
| `BCRYPT_ROUNDS` | Password hash cost (use 4 in tests) |
| `CORS_ORIGINS` | Comma-separated allowed frontend origins |
| `LLM_PROVIDER` / `LLM_MODEL` | LangChain chat model (wired later) |
| `EMBEDDING_MODEL` | Embedding model for RAG (wired later) |
| `OPENAI_API_KEY` / etc. | Provider secrets — set in `.env` only |

## Auth (public)

| Method | Path | Notes |
|--------|------|-------|
| `POST` | `/api/v1/auth/signup` | Email + password + display_name → bearer token |
| `POST` | `/api/v1/auth/login` | Email + password → bearer token |
| `GET` | `/api/v1/auth/me` | Requires `Authorization: Bearer …` |
| `DELETE` | `/api/v1/auth/session` | Revokes current session |

## Settings (authenticated)

| Method | Path | Notes |
|--------|------|-------|
| `GET` | `/api/v1/settings/ai-credential` | Status only (`configured`, `provider`, `key_hint`) |
| `PUT` | `/api/v1/settings/ai-credential` | Encrypt + store provider API key (write-only) |
| `DELETE` | `/api/v1/settings/ai-credential` | Remove stored key |

Set `PERSISTENCE_BACKEND=postgres` and `SECRETS_FERNET_KEY` for durable users + encrypted keys.
Sessions remain in-memory until a later persistence pass.

## Next steps

1. Persist sessions in PostgreSQL
2. Wire LangChain chat routes using `GetDecryptedAiApiKeyUseCase`
3. Provision pgvector search adapters
