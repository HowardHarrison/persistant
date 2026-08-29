---
name: feature-workflow
description: >-
  Enforces Persistant's consistent feature delivery flow across Architect,
  Frontend, and Backend agents. Use for any new feature, bugfix with contract
  impact, or multi-file change that needs propose → approve → implement.
---

# Feature workflow

## Branch

Work only on `development`. Do not create new git branches.

## Steps

1. **Triage** — Solution Architect (or parent agent acting as coordinator) classifies scope and owners.
2. **Docs** — Update `.cursor/docs/` drafts if product, architecture, API, or UI IA changes.
3. **Gates**
   - User-facing UI → wait for **UI approval**
   - API/data/auth shape → wait for **SAD/contract approval**
4. **Proposal** — Implementing agent posts Findings / Proposed Changes / Rationale / Impact; **no code until user confirms**.
5. **Implement** on `development` within approved scope.
6. **Self-check**
   - Frontend: `npm run typecheck && npm run lint && npm test`
   - Backend: `uv run ruff check src tests && uv run pytest`
   - Docker: `docker compose config`; hit `/api/v1/health` when API/infra changed
7. **Verify** — Different role or checklist; implementer cannot mark Done alone.
8. **Reconcile docs** — Keep API-CONTRACTS / UI-SPEC / ARCHITECTURE aligned with shipped behavior.

## Parallelism

After contracts are frozen, Frontend and Backend may work in parallel. Do not invent fields the other side does not expect.

## Response stub

```
PHASE: (triage | proposal | implementation | verification)
BRANCH: development
OWNERS: ...
APPROVALS: ...
BLOCKERS: ...
```
