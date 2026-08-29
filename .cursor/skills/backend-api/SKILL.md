---
name: backend-api
description: >-
  Persistant backend Clean Architecture and FastAPI patterns. Use when changing
  domain, use cases, ports, infrastructure adapters, or HTTP interfaces under
  backend/src.
---

# Backend API skill

## Layers

| Layer | Path | Rule |
|-------|------|------|
| Domain | `persistant/domain` | Entities, ports, exceptions — no FastAPI/SQLAlchemy |
| Application | `persistant/application` | Use cases + DTOs |
| Infrastructure | `persistant/infrastructure` | Adapters (memory/DB, bcrypt, future pgvector) |
| Interfaces | `persistant/interfaces` | FastAPI routes, schemas, deps |

Dependency rule: **interfaces → application → domain ← infrastructure**.

## Auth (current MVP)

- In-memory users/sessions until Postgres persistence is implemented
- Routes under `/api/v1/auth/*` — see `.cursor/docs/API-CONTRACTS.md`
- Config: `SESSION_TTL_SECONDS`, `BCRYPT_ROUNDS`, `CORS_ORIGINS`

## Adding an endpoint

1. Domain port/entity if needed
2. Use case + DTO
3. Adapter if persistence/external
4. HTTP schema + router + `deps.py` wiring
5. Pytest coverage under `backend/tests/`

## Commands

```bash
cd backend
uv sync --extra dev
uv run ruff check src tests
uv run pytest
uv run persistant
```
