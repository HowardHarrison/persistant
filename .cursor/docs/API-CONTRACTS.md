# API-CONTRACTS.md

**Status:** APPROVED (auth MVP + profile)  
**Owners:** Solution Architect, Backend  
**Base URL:** `/api/v1` (Docker same-origin) or `http://127.0.0.1:8000/api/v1`

## Error envelope

Non-2xx responses should expose:

```json
{
  "error": {
    "code": "STRING_CODE",
    "message": "Human-readable message"
  }
}
```

## Health

| Method | Path | Auth | Success |
|--------|------|------|---------|
| GET | `/health` | No | `200` `{ status, app_name, environment, version }` |

## Auth

### POST `/auth/signup`

Request:

```json
{
  "email": "string",
  "password": "string",
  "display_name": "string"
}
```

Success `201`:

```json
{
  "access_token": "string",
  "token_type": "bearer",
  "display_name": "string",
  "expires_in": 86400,
  "user_id": "string"
}
```

### POST `/auth/login`

Request: `{ "email", "password" }`  
Success `200`: same as signup token payload.

### GET `/auth/me`

Header: `Authorization: Bearer <access_token>`  
Success `200`:

```json
{
  "id": "uuid",
  "email": "string",
  "display_name": "string",
  "avatar_url": "string|null"
}
```

`avatar_url` is a same-origin API path (e.g. `/api/v1/media/avatars/{user_id}.jpg`) or `null`.

### PATCH `/auth/me`

Header: `Authorization: Bearer <access_token>`  
Request (partial; at least one field required):

```json
{
  "display_name": "string"
}
```

- Updates `display_name` only (1–80 chars after trim).  
- **Email is immutable** — clients must not send `email`; if sent, `422 VALIDATION_ERROR`.  
- Does not accept client-supplied `avatar_url` (use avatar upload/delete).

Success `200`: same shape as `GET /auth/me`.

### POST `/auth/me/avatar`

Header: `Authorization: Bearer <access_token>`  
`Content-Type: multipart/form-data` with field `file` (image).

Constraints: JPEG, PNG, or WebP; max 2 MB.

Success `200`: same shape as `GET /auth/me` (with updated `avatar_url`).  
Errors: `422 VALIDATION_ERROR` (type/size), `401 UNAUTHENTICATED`.

### DELETE `/auth/me/avatar`

Header: `Authorization: Bearer <access_token>`  
Success `200`: same shape as `GET /auth/me` with `avatar_url: null`.

### Media — avatars

`GET /media/avatars/{filename}` — public static file (no auth). Filenames are `{user_id}.{ext}`.

### DELETE `/auth/session`

Header: `Authorization: Bearer <access_token>`  
Success `204` empty body.

## Settings — AI credential

**Status:** APPROVED  
Auth: `Authorization: Bearer <access_token>` on all routes.  
Plaintext API keys are **write-only** (never returned after save).

### GET `/settings/ai-credential`

Success `200`:

```json
{
  "configured": true,
  "provider": "openai",
  "key_hint": "sk-...abcd"
}
```

When not configured: `{ "configured": false, "provider": null, "key_hint": null }`.

### PUT `/settings/ai-credential`

Request:

```json
{
  "provider": "openai",
  "api_key": "sk-..."
}
```

Success `204` empty body.  
Errors: `401 UNAUTHENTICATED`, `422 VALIDATION_ERROR`.

### DELETE `/settings/ai-credential`

Success `204` empty body.

## Dashboard

**Status:** APPROVED  
Auth: `Authorization: Bearer <access_token>`

### GET `/dashboard`

Success `200`:

```json
{
  "display_name": "string",
  "streak_days": 0,
  "xp": 0,
  "continue": null,
  "today_plan": [],
  "habits": [],
  "recent_notes": []
}
```

| Field | Type | Notes |
|-------|------|--------|
| `continue` | `{ "title", "href" } \| null` | Primary CTA; null when empty |
| `today_plan[]` | `{ "id", "title", "done" }` | Today's checklist |
| `habits[]` | `{ "id", "name", "completed" }` | Habit track for today |
| `recent_notes[]` | `{ "id", "title", "href" }` | Recent study notes |

MVP stub returns the caller's `display_name` with zeros/empty arrays until domain data exists.

## Progress

**Status:** APPROVED  
Auth: Bearer on all routes.  
Journal under `/progress/notes` is **life journaling**, not Study Notes.

### Hub — `GET /progress`

```json
{
  "activity_count_month": 0,
  "habit_count": 0,
  "habits_checked_in_today": 0,
  "journal_count": 0,
  "year": 2026,
  "month": 8
}
```

### Calendar — `GET /progress/calendar?year=&month=`

```json
{
  "year": 2026,
  "month": 8,
  "days": [{ "date": "2026-08-01", "activity_count": 0 }],
  "activities": [
    {
      "id": "uuid",
      "title": "string",
      "notes": null,
      "starts_at": "2026-08-01T09:00:00Z",
      "ends_at": null
    }
  ]
}
```

`POST /progress/calendar/activities` `{ title, notes?, starts_at, ends_at? }` → `201` activity  
`PATCH /progress/calendar/activities/{id}` partial update → `200` activity  
`DELETE /progress/calendar/activities/{id}` → `204`

### Habits — `GET /progress/habits`

```json
{
  "habits": [
    { "id": "uuid", "name": "string", "checked_in_today": false, "created_at": "..." }
  ]
}
```

`POST /progress/habits` `{ name }` → `201`  
`DELETE /progress/habits/{id}` → `204`  
`POST /progress/habits/{id}/check-in` → `204` (idempotent for today)

### Journal (path `/progress/notes` in UI) — `GET /progress/journal`

```json
{
  "entries": [
    {
      "id": "uuid",
      "title": "string",
      "body": "string",
      "entry_date": "2026-08-29",
      "updated_at": "..."
    }
  ]
}
```

`POST /progress/journal` `{ title, body, entry_date }` → `201`  
`GET /progress/journal/{id}` → `200`  
`PATCH /progress/journal/{id}` → `200`  
`DELETE /progress/journal/{id}` → `204`

## Study Notes

**Status:** APPROVED  
Auth: Bearer. Learning notes with structured blocks (not life journal).

### Block shape

```json
{ "id": "uuid", "type": "heading|paragraph|bullets|code", "text": "...", "items": ["..."], "language": "python" }
```

- `heading` / `paragraph`: require `text`
- `bullets`: require `items` (string array)
- `code`: require `text`; optional `language`

### Endpoints

`GET /study-notes?q=` → `{ "notes": [{ "id", "title", "subject", "preview", "updated_at" }] }`  
`POST /study-notes` `{ title, subject?, blocks }` → `201` full note  
`GET /study-notes/{id}` → full note  
`PATCH /study-notes/{id}` → full note  
`DELETE /study-notes/{id}` → `204`

Full note:

```json
{
  "id": "uuid",
  "title": "string",
  "subject": "string|null",
  "blocks": [],
  "created_at": "...",
  "updated_at": "..."
}
```

`q` filters title, subject, and block text/items (case-insensitive).

## Chat

**Status:** APPROVED  
Auth: Bearer on all routes.  
Uses the caller's encrypted AI API key from Settings. **No server-side conversation persistence** (MVP); client may send optional `history` for multi-turn context. Not RAG.

### POST `/chat/messages`

Request:

```json
{
  "message": "string",
  "history": [
    { "role": "user", "content": "string" },
    { "role": "assistant", "content": "string" }
  ]
}
```

| Field | Rules |
|-------|--------|
| `message` | Required; 1–4000 chars after trim |
| `history` | Optional; max 40 turns; each `role` is `user` or `assistant`; each `content` 1–4000 chars |

Success `200`:

```json
{
  "reply": "string"
}
```

Errors:

| Status | Code | When |
|--------|------|------|
| `401` | `UNAUTHENTICATED` | Missing/invalid session |
| `403` | `AI_KEY_REQUIRED` | No AI credential configured for the user |
| `422` | `VALIDATION_ERROR` | Bad message/history |
| `502` | `LLM_ERROR` | Provider/network/model failure |

Plaintext API keys are never returned. Decrypt only in-process for the LLM call.

## Planned (not frozen)

- Persist sessions in Postgres
- Habits 12-week heatmap
- Wire Progress / Study Notes into Dashboard overview
- AI summarize for study notes
- pgvector / RAG chat
- Streaming chat (SSE)

Mark new endpoints **DRAFT** here before FE/BE parallel work.
