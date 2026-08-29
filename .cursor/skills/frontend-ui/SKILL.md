---
name: frontend-ui
description: >-
  Persistant frontend and UI/UX implementation patterns for React, layout shell,
  tokens, and pages. Use when editing frontend/src, designing screens, or
  polishing dashboard UX.
---

# Frontend / UI skill

## Layout

- Shell: `components/layout/AppShell.tsx` + `Sidebar` + `TopBar` + `MobileBottomNav`
- Nav source of truth: `components/layout/nav-config.ts`
- Icons: `components/layout/NavIcons.tsx`

## Styling

- Tokens: `styles/tokens.css` — colors, radii, shell metrics, streak/XP
- Fonts: Outfit (display) + Plus Jakarta Sans (UI) via `index.html`
- Colocate component CSS next to the component

## App structure

- Routes: `app/router/routes.ts` + `AppRouter.tsx`
- API client: `lib/api/client.ts` (base URL `VITE_API_BASE_URL` or `/api/v1` in Docker)
- Auth session: `lib/auth/session.ts`

## UX checklist

- [ ] Works ≥900px (sidebar) and &lt;900px (bottom nav)
- [ ] Focus visible; meaningful labels on icon-only controls
- [ ] Loading / empty / error states planned for interactive views
- [ ] No new palette without updating tokens
- [ ] Matches self-improvement visual direction (teal learning-app, not purple-default)

## Commands

```bash
cd frontend
npm run typecheck
npm run lint
npm test
npm run dev
```
