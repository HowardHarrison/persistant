# UI-SPEC.md

**Status:** APPROVED (shell + dashboard + settings + profile + progress + chat)  
**Owners:** Solution Architect (IA), Frontend (visual)

## Product UI direction

Self-improvement dashboard: Brilliant-like structure, Duolingo-like motivational energy, SoloLearn-like compact nav clarity. Teal learning-app palette; Outfit + Plus Jakarta Sans.

## Shell

| Region | Behavior |
|--------|----------|
| Top bar | Brand mark + name, streak + XP chips (mock), theme toggle, profile avatar menu |
| Sidebar (>=900px) | Primary nav from `nav-config`; Progress submenu when on `/progress/*` |
| Main | Scrollable content, max width token `--shell-main-max-width` |
| Bottom nav (<900px) | Same primary destinations with icons + short labels |

## Primary destinations

1. Dashboard `/`
2. Progress `/progress` (+ Calendar, Habits, Journal at `/progress/notes`)
3. Study Notes `/study-notes`
4. Chat `/chat`
5. Settings `/settings`

## Public screens

- Sign in `/sign-in`
- Sign up `/sign-up`

## Top bar profile menu (APPROVED)

| Control | Behavior |
|---------|----------|
| Avatar button | Right of theme toggle; shows image or initials from `GET /auth/me` |
| Menu | Opens on click: **Settings** (navigate `/settings`), **Sign out** (revoke session) |
| Removed from top bar | Text links “Settings” and always-visible “Sign out” (moved into menu) |

## Settings `/settings` (APPROVED)

| Block | Behavior |
|-------|----------|
| Profile | Avatar preview + change/remove; editable `display_name`; email read-only (not editable yet) |
| Profile actions | Save name (PATCH `/auth/me`); upload avatar (POST); remove avatar (DELETE) |
| AI provider | Provider select (`openai` MVP), password-style API key field |
| Actions | Save (PUT), Remove (DELETE when configured) |
| Status | Configured status with hint — never show full key after save |
| States | Loading status · Saving · Error · Success toast/message |

## Dashboard `/` (APPROVED)

| Block | Behavior |
|-------|----------|
| Greeting | Time-of-day hello + `display_name` from API |
| Motivation | Streak days + XP chips from API |
| Continue | CTA from `continue` or empty/disabled state |
| Today plan | List bound to `today_plan` |
| Habits today | Rows bound to `habits` |
| Recent notes | Links bound to `recent_notes` |
| States | Loading · Empty sections · Error · Success |

## Progress (APPROVED)

| Route | Behavior |
|-------|----------|
| `/progress` | Hub with summary cards linking to Calendar, Habits, Journal |
| `/progress/calendar` | Month grid + activity list; create/edit/delete (date+time) |
| `/progress/habits` | Habit list; create; once-per-day check-in; delete |
| `/progress/notes` | Life journal (not Study Notes): list + create/edit/delete |

## Study Notes `/study-notes` (APPROVED)

| Block | Behavior |
|-------|----------|
| List | Search (`q`) over title/subject/body blocks; open note |
| Editor | Title, optional subject/tag, ordered blocks |
| Blocks | heading, paragraph, bullets, code — add/remove/reorder |
| Actions | Create, save, delete |
| States | Loading · Empty · Error · Success |

## Chat `/chat` (APPROVED)

| Block | Behavior |
|-------|----------|
| Gate | On load: `GET /settings/ai-credential`. If `configured === false`, show empty state + CTA to `/settings` (no composer) |
| Thread | In-session only (refresh clears). User/assistant bubbles; scroll to latest |
| Composer | Text input + Send; disabled while sending or when gated |
| Send | `POST /chat/messages` with `message` + prior turns as `history` |
| Errors | Show inline: missing key (`AI_KEY_REQUIRED` → prompt Settings), validation, LLM failure |
| States | Checking key · Gated · Idle · Sending · Error |

## UI gate

New screens or IA changes: Frontend proposes → **user approves** → implement on `development`.
