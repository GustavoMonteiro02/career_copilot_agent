# API Reference

## Authentication

### `GET /auth/me`
Returns the current auth/session status. Public route.

### `POST /auth/signup`
Create a new user account.

Request body:
```json
{
  "username": "gustavo",
  "email": "you@example.com",
  "password": "StrongPass123",
  "display_name": "Gustavo Monteiro"
}
```

### `POST /auth/login`
Log in with username or email plus password. Sets an HTTP-only session cookie.

Request body:
```json
{
  "identifier": "gustavo",
  "password": "StrongPass123"
}
```

### `POST /auth/logout`
Clears the current session cookie and revokes the server-side session when available.

## Health

- `GET /health/live`
- `GET /health/ready`

## Protected workflows

These require a valid logged-in session or a valid bearer token:

- `GET /profile`
- `POST /jobs/fit`
- `POST /writing/recruiter-reply`
- `POST /writing/cover-letter`
- `POST /study/explain`
- `POST /ingestion/text`
- `POST /ingestion/upload`
- `GET /drafts`
- `POST /feedback`

## Admin-only routes

These require `owner` or `admin`:

- `GET /admin/status`
- `POST /admin/pinecone/sync`
- `GET /admin/observability/summary`
- `GET /admin/generated-outputs`
- `GET /admin/approval-log`
- `GET /admin/job-descriptions`
- `GET /admin/conversation-memory`
- `GET /admin/document-ingestion`
- `GET /admin/audit-log`
