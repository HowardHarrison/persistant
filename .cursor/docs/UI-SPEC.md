# UI-SPEC.md

**Status:** APPROVED (shell)  
**Owners:** Solution Architect (IA), Frontend (visual)

## Product UI direction

Self-improvement dashboard: Brilliant-like structure, Duolingo-like motivational energy, SoloLearn-like compact nav clarity. Teal learning-app palette; Outfit + Plus Jakarta Sans.

## Shell

| Region | Behavior |
|--------|----------|
| Top bar | Brand mark + name, streak + XP chips (mock), theme toggle, Settings, Sign out |
| Sidebar (≥900px) | Primary nav from `nav-config`; Progress submenu when on `/progress/*` |
| Main | Scrollable content, max width token `--shell-main-max-width` |
| Bottom nav (&lt;900px) | Same primary destinations with icons + short labels |

## Primary destinations

1. Dashboard `/`
2. Progress `/progress` (+ Calendar, Habits, Notes)
3. Study Notes `/study-notes`
4. Chat `/chat`
5. Settings `/settings`

## Public screens

- Sign in `/sign-in`
- Sign up `/sign-up`

## Settings `/settings` (APPROVED)

| Block | Behavior |
|-------|----------|
| AI provider | Provider select (`openai` MVP), password-style API key field |
| Actions | Save (PUT), Remove (DELETE when configured) |
| Status | “Not configured” or “Configured · openai · hint” — never show full key after save |
| States | Loading status · Saving · Error · Success toast/message |

## Dashboard `/` (APPROVED)

| Block | Behavior |
|-------|----------|
| Greeting | Time-of-day hello + `display_name` from API |
| Motivation | Streak days + XP chips from API |
| Continue | CTA from `continue` or empty/disabled state |
| Today’s plan | List bound to `today_plan` (empty copy when `[]`) |
| Habits today | Rows/chips bound to `habits` |
| Recent notes | Links bound to `recent_notes` |
| States | Loading · Empty sections · Error · Success |

## States to plan per interactive page

Loading · Empty · Error · Success — placeholders OK until feature build.

## UI gate

New screens or IA changes: Frontend proposes → **user approves** → implement on `development`.