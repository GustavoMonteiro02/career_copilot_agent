# Architecture

## Purpose

Career Copilot Agent is a grounded, production-ready assistant for career workflows. It combines:
- **Structured data** — Profile modes, skills, experiences, projects, certifications
- **Retrieved knowledge** — Seed data + user-ingested documents with rich metadata
- **LLM generation** — Pluggable providers (Gemini, OpenAI, Groq) with graceful fallbacks
- **Human approval** — Draft workflows with approve/reject/feedback lifecycle
- **Workspace isolation** — Per-user runtime storage with full audit trail
- **Customization** — Tone, focus areas, templates, presets, and quality feedback loops

## System Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                       Frontend SPA (/app)                        │
│                  Vanilla JS + Event Delegation                   │
│  ┌─────────────┬──────────────┬─────────────┬─────────────────┐  │
│  │  Job Fit    │  Recruiter   │   Cover     │    Knowledge    │  │
│  │   Panel     │   Panel      │  Letter     │    & Admin      │  │
│  │             │              │   Panel     │    Panels       │  │
│  └──────────────────────────────────────────────────────────────┘
└──────────────────────────────────────────────────────────────────┘
              │
              ▼
┌──────────────────────────────────────────────────────────────────┐
│                      HTTP Requests (JSON)                        │
│          Session Cookies + Bearer Token (optional)               │
└──────────────────────────────────────────────────────────────────┘
              │
              ▼
┌──────────────────────────────────────────────────────────────────┐
│                          FastAPI Routes                          │
│  ┌──────────────┬──────────────┬──────────────┬──────────────┐   │
│  │ auth.py      │ jobs.py      │ writing.py   │ ingestion.py │   │
│  │ drafts.py    │ study.py     │ presets.py   │ health.py    │   │
│  └──────────────┬──────────────┬──────────────┬──────────────┘   │
└──────────────────────────────────────────────────────────────────┘
              │
              ▼
┌──────────────────────────────────────────────────────────────────┐
│        Middleware (Tracing, Auth, Security, Gzip)               │
└──────────────────────────────────────────────────────────────────┘
              │
              ▼
┌──────────────────────────────────────────────────────────────────┐
│              CareerCopilotOrchestrator                           │
│  Routes requests to services based on workflow type             │
└──────────────────────────────────────────────────────────────────┘
              │
    ┌─────────┼─────────┬──────────┬──────────┬──────────┐
    ▼         ▼         ▼          ▼          ▼          ▼
┌─────────┐┌────────┐┌───────┐┌────────┐┌─────────┐┌───────┐
│Profile  ││Job Fit ││Writer ││Study   ││Ingest   ││Observ.│
│Repo     ││Scoring ││Service││Service ││Service  ││Service│
└─────────┘└────────┘└───────┘└────────┘└─────────┘└───────┘
    │         │         ├────────┐  │
    │         │         ▼        ▼  │
    │         │      ┌──────┐ ┌─────────┐
    │         │      │ LLM  │ │Retriever│
    │         │      │Svc   │ └─────────┘
    │         │      └──────┘      │
    │         │                    ├──────┬──────────┐
    │         │                    ▼      ▼          ▼
    │         │            ┌──────────┐┌────────┐┌──────────┐
    │         │            │Keyword   ││Pinecone││Metadata  │
    │         │            │Search    ││Vector  ││Enrichment│
    │         │            └──────────┘└────────┘└──────────┘
    │         │
    ▼         ▼
  ┌─────────────────────────────────────┐
  │     User Workspace Storage          │
  │  data/runtime/users/<user_id>/     │
  │                                     │
  │  ├─ drafts.json                     │
  │  ├─ user_chunks.json                │
  │  ├─ presets.json                    │
  │  ├─ approval_log.json               │
  │  ├─ feedback.json                   │
  │  ├─ audit_log.json                  │
  │  └─ observability.json              │
  └─────────────────────────────────────┘
```

## Core Services

### JobFitScoringService
Weighted analysis across 7 dimensions:
- Role and technology alignment (30%)
- Seniority alignment (15%)
- Culture and organization (20%)
- Work model clarity (10%)
- Salary transparency (10%)
- Growth potential (10%)
- Red flag penalties (5%)

Accepts optional `focus_area` and `desired_outcome` to refine retrieval context.

### WritingService
Generates grounded drafts using:
- Retrieval-enhanced LLM prompts with system/user role separation
- Fallback templates when LLM is unavailable
- Profile mode resolution for tone and skills alignment
- Customization support for tone, application type, key points (recruiter reply) and motivation (cover letter)
- Template draft guidance for style consistency

### StudyService
Creates learning resources with:
- Big picture explanation
- Examples, theory, step-by-step guides, analogies, Q&A scenarios
- Optional quiz generation
- Profile mode context for relevance

### IngestionService
Processes documents with:
- Text input with metadata (label, source type, document type, tags)
- File uploads (PDF, DOCX, TXT, Markdown)
- Rich metadata extraction (document type, role family, language)
- Optional Pinecone sync for cloud retrieval

### ProfileRepository
Per-user persistence for:
- Seed profile data
- Profile overrides
- User-ingested chunks
- Drafts and approval logs
- Generated outputs
- Conversation memory
- Document metadata
- Observability traces
- Audit events

## Data Model & Storage

### Seed Data (`data/seed/`)
- `profile.json` — Gustavo's structured profile (experiences, projects, skills, certifications)
- `source_chunks.json` — Pre-indexed knowledge base
- `certifications_full.txt` — Detailed certification notes
- `project_notes.md` — Project delivery context

### User Workspaces (`data/runtime/users/<user_id>/`)

**Workflow Outputs:**
- `drafts.json` — Generated drafts (job fit, recruiter reply, cover letter, study) with approval state
- `generated_outputs.json` — Complete results with metadata, rationale, sources

**Knowledge:**
- `user_chunks.json` — Ingested documents with vector-ready metadata
- `job_descriptions.json` — Parsed job postings with metadata
- `conversation_memory.json` — Recruiter thread history
- `document_ingestion.json` — Ingestion events and document lifecycle

**Configuration:**
- `profile_overrides.json` — User customization (profile modes, skills, preferences)
- `presets.json` — Saved workflow configurations and draft templates

**Quality & Operations:**
- `approval_log.json` — Approval/rejection decisions with timestamps and rationales
- `feedback.json` — Quality feedback on generated outputs (good, needs_rewrite, too_generic, too_ai_sounding)
- `observability.json` — Recent traces (request ID, trace ID, duration, status)
- `audit_log.json` — Structured audit events (who, what, when, why)

## Observability design

The middleware creates:
- a `trace_id`
- a `request_id`
- user/workspace context

This feeds:
- request metrics
- recent trace history
- structured audit events
- an observability summary endpoint for the UI

## Retrieval design

### Local mode
- keyword retrieval over seed + active runtime chunks
- richer ranking using document type, tags, and verified metadata

### Pinecone mode
- syncs richer metadata per record
- supports future filtering by chunk type, role family, language, audience, and verification

Suggested metadata fields now include:
- `source`
- `label`
- `document_type`
- `chunk_type`
- `role_family`
- `verified`
- `language`
- `audience`
- `tags`

## Future direction

This architecture is ready to evolve toward a fuller LangGraph workflow such as:
`retrieve -> analyze -> draft -> save pending approval -> approve -> send`


## Runtime and security layer

- Bearer-token auth is enabled by default and resolved before protected routes run.
- Admin routes require an `owner` or `admin` role.
- Runtime protection includes CORS, trusted-host enforcement, gzip compression, upload size limits, and response security headers.
- Health is split into liveness (`/health/live`) and readiness (`/health/ready`).
