# PRODUCT.md

**Status:** APPROVED (MVP)  
**Owner:** Solution Architect

## Vision

Persistant is a **self-improvement study workspace**: plan the day, track habits/progress, capture notes, and chat with AI assistance — with a motivating learning-app feel (SoloLearn / Duolingo / Brilliant).

## Personas (MVP)

- **Solo learner** — wants a calm dashboard, streak motivation, and quick access to notes/chat.
- **Builder (dev)** — runs the stack locally via Docker or hybrid Vite + compose API.

## MVP scope

| In | Out (later) |
|----|-------------|
| Auth (signup/login/session); profile name/avatar | Social / OAuth; email change |
| App shell (sidebar, top bar, mobile nav) | Native mobile apps |
| Settings: profile + encrypted AI API key | Multi-provider vault UI |
| Chat (gated on AI key; session-only thread) | Full RAG chat + pgvector; persisted history; streaming |
| Progress, Study Notes | — |
| Docker stack (db, api, web) | Cloud production hardening |
| Mock streak/XP in top bar | Real gamification persistence |

## Business rules

- Signed-out users only reach sign-in / sign-up.
- Sessions expire per `SESSION_TTL_SECONDS`; logout revokes server session.
- Restarting in-memory auth store clears users (until Postgres persistence).

## Success signals (MVP)

- User can sign up, land in shell, navigate primary routes on desktop and mobile.
- `docker compose up --build` serves web on `:8080` with working `/api` proxy.
