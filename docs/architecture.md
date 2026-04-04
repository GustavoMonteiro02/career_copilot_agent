# Architecture

## Purpose

Career Copilot Agent is a grounded personal assistant for career workflows. It combines:
- structured profile facts
- retrievable source chunks
- optional Pinecone retrieval
- optional hosted LLM generation
- human-in-the-loop draft approval
- runtime knowledge ingestion
- observability and auditability
- optional authentication and user/workspace isolation

## High-level architecture

```mermaid
flowchart TD
    UI[Frontend /app] --> API[FastAPI Routes]
    API --> MW[Trace/Auth Middleware]
    MW --> ORCH[CareerCopilotOrchestrator]
    ORCH --> REPO[ProfileRepository per user]
    ORCH --> SCORE[JobFitScoringService]
    ORCH --> WRITER[WritingService]
    ORCH --> STUDY[StudyService]
    ORCH --> INGEST[IngestionService]
    ORCH --> OBS[Observability + Audit]
    WRITER --> RETR[Retriever]
    STUDY --> RETR
    RETR --> KEYWORD[KeywordRetriever]
    RETR --> PINECONE[PineconeRetriever]
    WRITER --> LLM[LLMService]
    STUDY --> LLM
    REPO --> SEED[data/seed]
    REPO --> USERDATA[data/runtime/users/<user_id>/*.json]
```

## Important runtime stores

Each user/workspace now has separate runtime files under `data/runtime/users/<user_id>/`.

Key stores:
- `profile_overrides.json`
- `user_chunks.json`
- `drafts.json`
- `generated_outputs.json`
- `approval_log.json`
- `job_descriptions.json`
- `conversation_memory.json`
- `document_ingestion.json`
- `observability.json`
- `audit_log.json`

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
