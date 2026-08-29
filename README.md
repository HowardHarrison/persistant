# Persistant

Local study workspace MVP (Cursor Hackathon build).

## Cursor agents

Team setup lives under `.cursor/` and is orchestrated by root [`AGENTS.md`](./AGENTS.md).

| Agent | Invoke | Focus |
|-------|--------|--------|
| Solution Architect | `/solution-architect` | Business, system design, contracts |
| Frontend | `/frontend` | React UI/UX |
| Backend | `/backend` | API, Docker/DevOps, security |

Docs: [`.cursor/docs/`](./.cursor/docs/README.md) · Skills: `.cursor/skills/`  
All implementation goes on the **`development`** branch.

## Quick start with Docker

Requires [Docker Desktop](https://www.docker.com/products/docker-desktop/).

```bash
cp .env.example .env
docker compose up --build
```

| Service | URL |
|---------|-----|
| Web (nginx + SPA) | http://localhost:8080 |
| API docs | http://localhost:8000/docs |
| Health | http://localhost:8000/api/v1/health |
| Postgres | `localhost:5432` (user/db from `.env`) |

Stop: `docker compose down`  
Reset DB volume: `docker compose down -v`

### Develop (hybrid — recommended)

Run Postgres + API in Docker; keep Vite on the host for fast UI reloads:

```bash
docker compose up db api -d --build
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173 — the frontend talks to the API on port 8000.

API hot-reload inside Docker:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up api db --build
```

## Frontend (without Docker)

```bash
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173

Useful scripts: `npm run build`, `npm run typecheck`, `npm run lint`, `npm test`

## Backend (without Docker)

```bash
cd backend
uv sync --extra dev
cp .env.example .env
uv run persistant
```

See `backend/README.md` for auth endpoints and architecture.
