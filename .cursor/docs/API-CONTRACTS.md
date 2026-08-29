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

## Planned (not frozen)

- Persist users/sessions in Postgres
- Progress / habits / notes / chat resources
- Streak & XP read models for top bar

Mark new endpoints **DRAFT** here before FE/BE parallel work.
