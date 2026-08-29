# WORKFLOW.md

**Status:** APPROVED  
**Owner:** Solution Architect

## Agents

| Invoke | Role |
|--------|------|
| `/solution-architect` | Business + system design + contracts |
| `/frontend` | React UI/UX |
| `/backend` | API + Docker/DevOps + security |

## Happy path for a feature

```
User request
    ↓
Solution Architect (triage, docs, task split)
    ↓
UI approval? ──yes──→ Frontend proposal → user OK
    ↓
Contract approval? ──yes──→ freeze API-CONTRACTS / ARCHITECTURE
    ↓
Parallel implement on development (Frontend ‖ Backend)
    ↓
Self-check (each owner)
    ↓
Cross-verify (other role or checklist)
    ↓
Docs reconciliation
```

## Branching

**Only `development`.** See root `AGENTS.md`.

## Skills to load

- Always for multi-step work: `feature-workflow`
- FE: `frontend-ui`
- BE: `backend-api`
- Infra/sec: `devops-security`
- Docs/contracts: `architecture-contracts`

## Definition of Done (feature)

- [ ] Acceptance criteria met
- [ ] Contracts/docs updated
- [ ] On `development`
- [ ] Self-check commands green
- [ ] Independent verification noted
- [ ] No secrets committed
