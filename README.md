# Career Copilot Agent

<<<<<<< HEAD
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
=======
A sophisticated, production-ready personal AI career copilot for Gustavo Monteiro. Combines structured profile data, retrieval-grounded LLM generation, human-in-the-loop draft approval, and multi-user workspace isolation.

## Core Features

### Career Workflows
- **Job Fit Analysis** — Weighted scoring across role, seniority, culture, work model, salary transparency, growth potential, with customizable focus areas and desired outcomes
- **Recruiter Reply Drafting** — Grounded responses with tone, reply type, and key points customization; pending approval state for human review
- **Cover Letter Generation** — Personalized letters using job context, motivation, tone preferences, and profile alignment
- **Study/Explanation Mode** — Learning assistant with examples, theory, step-by-step guides, analogies, Q&A scenarios, and optional quizzes

### Knowledge Management
- **Runtime Ingestion** — Add CV, recruiter threads, job descriptions, project notes, and study materials via text or file upload
- **Retrieval-Grounded Generation** — All drafts sourced from ingested documents and seed profile data
- **Reusable Templates & Presets** — Save favorite workflow configurations and draft templates for rapid iteration
- **Document Lifecycle** — Archive, restore, or delete ingested sources while maintaining audit trail

### Quality & Feedback
- **Draft Approval Workflow** — Approve, reject, or iterate on generated drafts before action
- **Feedback System** — Mark results as good, needs rewrite, too generic, or too AI-sounding; feeds training insights
- **Result Export** — Download job fit analysis, drafts, and study notes as formatted text files
- **Evidence Mapping** — View matched experiences, projects, and sources used in generation

### Technical Excellence
- **FastAPI backend** with Pydantic validation
- **Single-page frontend** at `/app` with vanilla JS and delegation-based event handling
- **Authentication** — Sign-up, session-based login with HTTP-only cookies; first user becomes owner
- **Multi-user workspaces** — Isolated runtime data per user under `data/runtime/users/<user_id>/`
- **Pinecone integration** — Optional cloud retrieval with rich metadata (source, document type, tags, role family, language)
- **LLM abstraction** — Pluggable providers (Gemini, OpenAI, Groq) with graceful fallbacks
- **Observability** — Trace IDs, audit logs, request metrics, and admin dashboard
- **Production middleware** — CORS, CSP headers, gzip, upload limits, security headers, readiness checks
- **Docker support** — Dev bind-mount with auto-reload; production-ready compose config
>>>>>>> origin/Custumize-Prompt_pages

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
<<<<<<< HEAD
=======
# Authentication
>>>>>>> origin/Custumize-Prompt_pages
AUTH_ENABLED=true
USERS_OPEN_SIGNUP=true
SESSION_COOKIE_NAME=career_copilot_session
SESSION_TTL_HOURS=168
COOKIE_SECURE=false
COOKIE_SAMESITE=lax

<<<<<<< HEAD
USE_LLM=true
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.5-flash
GEMINI_API_KEY=your_gemini_key

=======
# LLM Configuration
USE_LLM=true
LLM_PROVIDER=gemini              # or openai, groq
LLM_MODEL=gemini-2.5-flash
GEMINI_API_KEY=your_gemini_key

# Pinecone (optional)
>>>>>>> origin/Custumize-Prompt_pages
USE_PINECONE=true
PINECONE_API_KEY=your_pinecone_key
PINECONE_INDEX=career-copilot
PINECONE_NAMESPACE=career-profile
<<<<<<< HEAD
=======
PINECONE_INDEX_HOST=your-index-host.pinecone.io

# Profile & User Defaults
PROFILE_MODE_DEFAULT=Senior RPA Engineer
LANGUAGE_DEFAULT=en
>>>>>>> origin/Custumize-Prompt_pages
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

<<<<<<< HEAD
## Useful endpoints

- `GET /health/live`
- `GET /health/ready`
=======
## Key Endpoints

### Health & Status
- `GET /health/live` — Liveness probe
- `GET /health/ready` — Readiness probe
- `GET /admin/status` — Provider configuration status (admin-only)

### Workflows
- `POST /job-fit/analyze` — Score a job against profile
- `POST /writing/recruiter-reply` — Generate reply to recruiter message
- `POST /writing/cover-letter` — Create personalized cover letter
- `POST /study/explain` — Explain a topic with learning resources

### Knowledge
- `POST /ingestion/text` — Paste a document into the knowledge base
- `POST /ingestion/upload` — Upload a file (PDF, DOCX, TXT)
- `GET /documents` — List ingested documents with archive/restore options

### Draft Management
- `GET /drafts` — List pending and completed drafts
- `POST /drafts/{id}/approve` — Approve a draft
- `POST /drafts/{id}/reject` — Reject and remove a draft
- `POST /feedback` — Submit quality feedback on a result

### Presets & Customization
- `GET /presets` — List saved workflow presets and templates
- `POST /presets` — Save a new preset
- `DELETE /presets/{id}` — Remove a preset

See [API Reference](docs/api-reference.md) for complete details.

## Documentation

- [**Architecture**](docs/architecture.md) — System design, data model, retrieval strategy, and service layer
- [**API Reference**](docs/api-reference.md) — Complete endpoint specifications with JSON schemas for all workflows
- [**Frontend Guide**](docs/frontend-guide.md) — Step-by-step UI usage for each workflow and feature
- [**Customization Guide**](docs/customization-guide.md) — Deep dive into workflow customization options (tone, focus areas, key points, etc.)
- [**Setup Guide**](docs/setup.md) — Detailed installation and configuration instructions
- [**Production Readiness**](docs/production.md) — Deployment, scaling, and monitoring guidance
- [**Data Model**](docs/data-model.md) — JSON schema and storage structure details

## Project Structure

```
app/
├── main.py                 # FastAPI app initialization
├── agents/
│   ├── orchestrator.py     # Request routing to services
│   └── langgraph_workflow.py
├── api/routes/             # API endpoints by feature
│   ├── auth.py, jobs.py, writing.py, ingestion.py, etc.
│   └── deps.py             # Dependency injection
├── core/
│   ├── auth.py             # Session and token handling
│   ├── config.py           # Environment configuration
│   ├── logging.py          # Structured logging
│   ├── observability.py    # Trace/audit infrastructure
│   └── runtime_context.py  # Request context
├── models/                 # Pydantic request/response schemas
├── services/               # Business logic
│   ├── llm.py              # LLM provider abstraction
│   ├── retrieval.py        # Keyword and Pinecone retrieval
│   ├── scoring.py          # Job fit weighted analysis
│   ├── writer.py           # Draft generation with tone customization
│   ├── study.py            # Learning resources
│   └── ingestion.py        # Document processing
├── repositories/           # Data access layer
│   └── profile_repository.py
└── static/                 # Frontend SPA
    ├── index.html          # Single page with all workflows
    ├── app.js              # Event handling and API calls
    └── styles.css
    
data/
├── seed/                   # Pre-loaded knowledge base
│   ├── profile.json
│   ├── source_chunks.json
│   ├── project_notes.md
│   └── certifications_full.txt
└── runtime/users/          # Per-user workspace storage
    └── <user_id>/
        ├── drafts.json
        ├── user_chunks.json
        ├── presets.json
        ├── approval_log.json
        ├── feedback.json
        └── [other runtime files]

tests/
├── conftest.py             # Pytest fixtures
└── test_*.py               # Feature tests
```

## Key Design Decisions

1. **Retrieval-Grounded Generation** — All LLM outputs reference ingested documents and seed profile data, preventing hallucinated experiences or skills

2. **Human-in-the-Loop Drafts** — All generated content stays in pending state until approved, with easy rejection and rewrite paths

3. **Multi-User Isolation** — Each user's data is siloed under `data/runtime/users/<user_id>/` with no cross-contamination, enabling safe sharing of a single instance

4. **LLM Agnostic** — Pluggable provider layer supports Gemini, OpenAI, Groq, or graceful fallback to template-based generation when LLM is unavailable

5. **Customization as First-Class** — Tone, focus areas, motivations, and key points flow end-to-end from frontend form → backend model → service logic → LLM prompt/fallback template

6. **Rich Metadata** — All ingested documents carry metadata (source, type, tags, language, verified status) enabling smart retrieval and future filtering

7. **Observability Built-In** — Trace IDs, structured audit events, and performance metrics available from the start for production monitoring and compliance
>>>>>>> origin/Custumize-Prompt_pages
- `GET /auth/me`
- `POST /auth/signup`
- `POST /auth/login`
- `POST /auth/logout`

## Copy and export actions

Generated job-fit reports, recruiter replies, cover letters, study outputs, drafts, and the saved profile can be copied directly from the UI or exported as local files for reuse outside the app.
