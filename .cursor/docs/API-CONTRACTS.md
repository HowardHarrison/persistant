# API-CONTRACTS.md

**Status:** APPROVED (auth MVP)  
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
Success `200`: `{ "id", "email", "display_name" }`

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

## Planned (not frozen)

- Persist sessions in Postgres (users + AI credentials are Postgres when `PERSISTENCE_BACKEND=postgres`)
- Progress / habits / notes / chat write APIs (dashboard will consume real data)
- Streak & XP persistence for top bar

Mark new endpoints **DRAFT** here before FE/BE parallel work.
