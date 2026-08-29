# ARCHITECTURE.md

**Status:** APPROVED (MVP)  
**Owner:** Solution Architect

## Context

```
[Browser]
    |  HTTP
[web: nginx SPA] ----/api/*----> [api: FastAPI]
                                      |
                                 [db: Postgres+pgvector]
```

Hybrid local: Vite (`:5173`) → API (`:8000`) directly; Compose still runs `db` (+ optional `api`).

## Backend shape

Clean Architecture packages under `backend/src/persistant/`:

- **domain** — entities, ports, exceptions
- **application** — use cases, DTOs
- **infrastructure** — memory repos (MVP), bcrypt, future SQLAlchemy/pgvector
- **interfaces** — FastAPI routes, schemas, deps

## Frontend shape

- `app/` — router, providers, theme
- `components/layout` — shell chrome (shared `nav-config`)
- `pages/` — route screens
- `lib/api`, `lib/auth` — HTTP + session token storage

## Key decisions

| Decision | Choice | Note |
|----------|--------|------|
| Auth users | Postgres when `PERSISTENCE_BACKEND=postgres`; else memory (tests) | Sessions remain in-memory for now |
| AI API keys | Encrypted at rest (Fernet) in `user_ai_credentials` | Master key `SECRETS_FERNET_KEY`; never returned to client |
| API style | Versioned REST `/api/v1` | OpenAPI via FastAPI |
| FE deploy | Static build + nginx proxy | `VITE_API_BASE_URL=/api/v1` |
| Vectors | pgvector extension on init | Store adapter still stub |

## Trust boundaries

- Browser holds bearer token (session helper) — treat XSS as critical.
- API validates auth on protected routes; CORS limited to known origins.
- DB credentials and `SECRETS_FERNET_KEY` only via env / Compose — never in images or git.
- User provider API keys: encrypt on write, decrypt only in-process for LLM calls; log hints only.
