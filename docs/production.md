# Production notes

## Authentication

This version uses account sign-up and login with an HTTP-only session cookie.

- users sign up first
- users log in second
- the first signed-up user becomes the `owner`
- later users default to `user`
- optional service bearer tokens can still be configured for admin or automation scenarios

## Deployment recommendations

Use HTTPS in production and set:

```env
APP_ENV=production
COOKIE_SECURE=true
COOKIE_SAMESITE=lax
```

If your frontend is on a different origin and you need browser cookies across origins:

```env
COOKIE_SAMESITE=none
COOKIE_SECURE=true
```

Also configure:

```env
ALLOWED_ORIGINS=https://your-frontend-domain
ALLOWED_HOSTS=your-api-domain
```

## Health checks

- `/health/live` for liveness
- `/health/ready` for readiness

## Admin access

Admin endpoints require `owner` or `admin`. The first successful sign-up becomes `owner`, which is the recommended first-run bootstrap path.
