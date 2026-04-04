# Setup

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/app`.

## First run

1. Keep `AUTH_ENABLED=true`
2. Keep `USERS_OPEN_SIGNUP=true`
3. Visit the app in the browser
4. Create an account with the **Sign up** form
5. Log in with the same credentials
6. Start using the protected workflows

## Auth-related environment variables

```env
AUTH_ENABLED=true
USERS_OPEN_SIGNUP=true
SESSION_COOKIE_NAME=career_copilot_session
SESSION_TTL_HOURS=168
COOKIE_SECURE=false
COOKIE_SAMESITE=lax
COOKIE_DOMAIN=
```

### For HTTPS production

```env
COOKIE_SECURE=true
```

### For cross-site cookie usage

```env
COOKIE_SAMESITE=none
COOKIE_SECURE=true
```
