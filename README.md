# Career Copilot Agent

A portfolio-style personal AI career copilot for Gustavo Monteiro, now upgraded with real browser authentication: users sign up first, then log in, and the app stores their own workspace data under a separate runtime area.

## What this version includes

- FastAPI backend
- built-in frontend at `/app`
- sign-up + login auth flow with HTTP-only session cookies
- auth enabled by default
- first registered user becomes the `owner`; later users default to `user`
- optional service/admin bearer tokens still supported
- job-fit analysis with weighted score breakdown
- recruiter reply and cover letter drafting with evidence and pending approval state
- study/explanation mode
- Pinecone-ready retrieval with local keyword fallback
- Gemini/OpenAI/Groq-ready LLM abstraction
- runtime knowledge ingestion from pasted text or uploaded files
- draft approval workflow
- reusable templates and presets
- observability dashboard with recent traces, audit events, and entity counts
- multi-user runtime storage via per-user workspaces
- production-oriented middleware: CORS, trusted hosts, gzip, upload size limits, security headers, readiness checks
- Docker and docker-compose support

## Authentication model

- `AUTH_ENABLED=true` by default
- users **must sign up first, then log in**
- login creates an HTTP-only session cookie
- browser requests use the session cookie automatically
- optional bearer tokens remain available for service/admin workflows
- admin routes require `owner` or `admin`

The first successful sign-up becomes the `owner`, which is useful for first-run setup.

## Quick local run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/app`.

### First use

1. Open the app
2. Use the **Sign up** form in the sidebar
3. After sign-up succeeds, use the **Log in** form
4. The browser session cookie will be used automatically for the protected routes
5. Use the optional service token only for advanced admin/API workflows

## Recommended first-time `.env` setup

```env
AUTH_ENABLED=true
USERS_OPEN_SIGNUP=true
SESSION_COOKIE_NAME=career_copilot_session
SESSION_TTL_HOURS=168
COOKIE_SECURE=false
COOKIE_SAMESITE=lax

USE_LLM=true
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.5-flash
GEMINI_API_KEY=your_gemini_key

USE_PINECONE=true
PINECONE_API_KEY=your_pinecone_key
PINECONE_INDEX=career-copilot
PINECONE_NAMESPACE=career-profile
```

For HTTPS deployments, set:

```env
COOKIE_SECURE=true
```

If you host the frontend and API on different origins and need cross-site cookies, use:

```env
COOKIE_SAMESITE=none
COOKIE_SECURE=true
```

## Run with Docker

```bash
docker compose up --build
```

## Useful endpoints

- `GET /health/live`
- `GET /health/ready`
- `GET /auth/me`
- `POST /auth/signup`
- `POST /auth/login`
- `POST /auth/logout`

## Copy and export actions

Generated job-fit reports, recruiter replies, cover letters, study outputs, drafts, and the saved profile can be copied directly from the UI or exported as local files for reuse outside the app.
