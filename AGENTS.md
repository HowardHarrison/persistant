# AGENTS.md

Persistant agent operating guide. All Cursor agents and subagents must follow this file.

## Git branch policy

All feature work, fixes, refactors, docs, and Docker changes land on **`development`**.

- Do **not** create new branches (`feature/*`, `fix/*`, etc.).
- Before editing: `git checkout development` (pull/rebase from remote when relevant).
- Commit or push only when the user explicitly asks.
- If the working tree is not on `development`, switch before making changes.

## Team roles

| Agent | Path | Owns |
|-------|------|------|
| Solution Architect | `.cursor/agents/solution-architect.md` | Business intent, system design, API contracts, task split, approval gates |
| Frontend | `.cursor/agents/frontend.md` | React/TS UI, UX, a11y, design tokens, client API usage |
| Backend | `.cursor/agents/backend.md` | FastAPI clean architecture, auth, data, Docker/DevOps, security |

Invoke with `/solution-architect`, `/frontend`, `/backend`, or by describing the work so the parent agent delegates.

## Consistent feature flow

Every meaningful change follows:

1. **Architect** — clarify goal, update/confirm contracts in `.cursor/docs/`, propose task split.
2. **UI gate** — if user-facing: Frontend proposes UX; wait for user approval before UI build.
3. **SAD / contract gate** — Architect freezes shared contracts before parallel FE/BE work.
4. **Implement** — Frontend and/or Backend on `development` only (propose → user confirms → code).
5. **Self-check** — lint/typecheck/tests (and Docker health when infra changes).
6. **Independent verify** — another role or QA checklist; implementer does not self-approve as Done.

Shared playbook: `.cursor/skills/feature-workflow/SKILL.md`  
Docs index: `.cursor/docs/README.md`

## Product context

Persistant is a **self-improvement / study workspace** (Dashboard shell inspired by SoloLearn, Duolingo, Brilliant). Stack: React + Vite frontend, FastAPI + Clean Architecture backend, Postgres/pgvector (Docker).

## Hard constraints

- No secrets in source, commits, or docs — use `.env` / compose env only.
- Prefer proposal + explicit user approval before code edits (project coding standard).
- Keep FE/BE aligned to frozen API contracts in `.cursor/docs/API-CONTRACTS.md`.
- Docker is the standard run path for full stack; see root `README.md`.
