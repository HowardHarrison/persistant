---
name: devops-security
description: >-
  Persistant Docker, Compose, env, and API security checklist. Use for
  container changes, deploy setup, CORS, secrets, healthchecks, or security
  review of backend/infra.
---

# DevOps & security skill

## Docker topology

| Service | Role | Default port |
|---------|------|--------------|
| `db` | Postgres + pgvector | 5432 |
| `api` | FastAPI | 8000 |
| `web` | nginx SPA + `/api` proxy | 8080 |

Files: `docker-compose.yml`, `docker-compose.dev.yml`, `backend/Dockerfile`, `frontend/Dockerfile`, `frontend/nginx.conf`, `docker/db/init-pgvector.sql`.

## Commands

```bash
docker compose up --build
docker compose up db api -d --build          # hybrid FE on host
docker compose -f docker-compose.yml -f docker-compose.dev.yml up api db --build
docker compose down
docker compose down -v                       # wipe DB volume
```

## Security checklist

- [ ] No credentials in git; `.env` gitignored; examples use placeholders
- [ ] CORS origins explicit — no `*` with credentials
- [ ] Auth required on protected routes; logout revokes session
- [ ] Passwords hashed (bcrypt); never logged
- [ ] Health endpoint does not leak secrets
- [ ] Container runs without embedding `.env` secrets in the image
- [ ] User input validated at HTTP boundary (Pydantic)

## Production gate

DB drops, schema wipes, auth weakening, or public port exposure need explicit user approval.
