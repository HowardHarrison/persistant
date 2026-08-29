# Project Agents

Manual role playbooks for feature work. These files are **not** auto-invoked.
Attach or `@` the relevant agent markdown when you want that role to run.

## How to use

1. Pick the role that owns the current task.
2. Attach the matching file under `agents/` (and any listed docs).
3. Ask Cursor to act as that role only.
4. Hand off to the next role when the deliverable is ready.

Do not ask one agent to do another role’s job. Keep ownership boundaries clear.

## Available agents

| Role | File | Owns | Does not own |
|------|------|------|--------------|
| UI/UX Designer | [agents/ui-ux-designer.md](agents/ui-ux-designer.md) | Flows, screen specs, a11y, `docs/ui-ux/UI-SPEC.md` | Application source code |
| Solution Architect | [agents/solution-architect.md](agents/solution-architect.md) | BRD, SAD, contracts, gates, traceability | Feature code |
| Backend Developer | [agents/backend-developer.md](agents/backend-developer.md) | FastAPI, data model, services, **API security during build** | Frontend, UI spec |
| Frontend Developer | [agents/frontend-developer.md](agents/frontend-developer.md) | React/TS UI, **UI/UX QA during build** | API, backend, UI spec authoring |
| DevOps Engineer | [agents/devops-engineer.md](agents/devops-engineer.md) | Docker, env, setup, demo access, runtime hygiene | Feature code |

## QA and security (no separate agents)

Quality and security are **built into implementation**, not a separate handoff:

| Concern | Owner during implementation | Reference |
|---------|----------------------------|-----------|
| UI/UX QA, a11y, demo path | Frontend Developer | `docs/ui-ux/UI-SPEC.md`, `docs/solution-architect/TEST-PLAN.md` |
| API security, validation, safe AI writes | Backend Developer | `docs/backend/SECURITY-ASSESSMENT.md`, `TEST-PLAN.md` |
| Secrets, ports, Compose, deploy | DevOps Engineer | `docs/devops/SETUP.md`, `docs/event/SUBMISSION-CHECKLIST.md` |
| Contract alignment, scope cuts | Solution Architect | BRD, SAD, API, DATA-MODEL |

Each implementer marks `SELF_CHECK = PASS` only after their checklist passes.

## Typical handoff chain

```text
UI/UX Designer       →  UI_STATUS = APPROVED
Solution Architect   →  CONTRACT_FROZEN = YES
DevOps Engineer      →  compose healthy (Prompt 1)
Backend Developer    →  SELF_CHECK_PASS (core API + security checklist)
Frontend Developer   →  SELF_CHECK_PASS (UI + QA checklist)
Solution Architect   →  spot-check before submit (optional)
DevOps Engineer      →  submission demo access verified
```

Backend and frontend may run in parallel **after** contracts are frozen.

## Shared project docs

| Role folder | Key files |
|-------------|-----------|
| [docs/solution-architect/](docs/solution-architect/) | [BRD.md](docs/solution-architect/BRD.md), [SAD.md](docs/solution-architect/SAD.md), [TEST-PLAN.md](docs/solution-architect/TEST-PLAN.md) |
| [docs/ui-ux/](docs/ui-ux/) | [UI-SPEC.md](docs/ui-ux/UI-SPEC.md), [PITCH.md](docs/ui-ux/PITCH.md) |
| [docs/frontend/](docs/frontend/) | [README.md](docs/frontend/README.md) |
| [docs/backend/](docs/backend/) | [API.md](docs/backend/API.md), [DATA-MODEL.md](docs/backend/DATA-MODEL.md), [SECURITY-ASSESSMENT.md](docs/backend/SECURITY-ASSESSMENT.md) |
| [docs/devops/](docs/devops/) | [SETUP.md](docs/devops/SETUP.md) |
| [docs/event/](docs/event/) | [MVP-4H-PLAN.md](docs/event/MVP-4H-PLAN.md), [CURSOR-PROMPTS.md](docs/event/CURSOR-PROMPTS.md) |

## Approval gates

- **UI gate:** `docs/ui-ux/UI-SPEC.md` approved before Frontend Developer implements.
- **Architecture gate:** SAD + API + DATA-MODEL frozen before parallel implementation.
- **Self-check gate:** Each implementer completes their QA or security checklist before `SELF_CHECK = PASS`.
