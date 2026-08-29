---
name: architecture-contracts
description: >-
  How to maintain Persistant product, architecture, and API contract docs before
  implementation. Use when Solution Architect updates docs or freezes contracts
  for Frontend/Backend.
---

# Architecture & contracts skill

## Doc set (source of truth)

| Doc | Purpose |
|-----|---------|
| `.cursor/docs/PRODUCT.md` | Business goals, personas, MVP scope |
| `.cursor/docs/ARCHITECTURE.md` | System context, containers, key decisions |
| `.cursor/docs/API-CONTRACTS.md` | HTTP contracts FE/BE must share |
| `.cursor/docs/UI-SPEC.md` | Screens, IA, shell behavior |
| `.cursor/docs/WORKFLOW.md` | How the three agents collaborate |

## Rules

- Update contracts **before** coding when request/response shapes change.
- Mark status: `DRAFT` | `APPROVED` | `SUPERSEDED`.
- Breaking changes need user approval and a short migration note.
- Keep OpenAPI and `API-CONTRACTS.md` aligned when routes change.

## Freeze checklist

- [ ] Paths, methods, status codes listed
- [ ] Auth header / error envelope defined
- [ ] Frontend types can be derived without guessing
- [ ] Backend use cases mapped
- [ ] UI IA updated if navigation changes
