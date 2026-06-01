# Data Model and Memory Design

## Design goal

The project uses a **hybrid memory approach**:
- structured profile data for exact facts and behavioral rules
- chunked source material for retrieval and grounding

This is more reliable than using a vector database alone.

## Data sources

### `data/seed/profile.json`
Primary structured profile data.

Contains sections such as:
- `profile_core`
- `communication_rules`
- `job_fit_preferences`
- `learning_style`
- `skills`
- `education`
- `experiences`
- `projects`
- `certification_highlights`

### `data/seed/source_chunks.json`
Retrievable evidence chunks.

Each chunk includes:
- `id`
- `label`
- `source`
- `text`
- `tags`

These chunks are used by:
- keyword retrieval
- Pinecone sync and search
- source attribution in responses

### `data/seed/certifications_full.txt`
A long-form certification source file used as reference material.

### `data/seed/project_notes.md`
Additional notes about projects and implementation context.

### `data/runtime/profile_overrides.json`
Created at runtime when profile customization is saved.

Purpose:
- preserve editable preferences without modifying the seed file
- allow safe extension of the source profile

## Effective profile model

The active profile in memory is:

```text
effective_profile = deep_merge(seed_profile, runtime_overrides)
```

This means:
- the seed profile stays stable
- overrides can change only the necessary fields
- nested structures are merged recursively

## Structured profile sections

### Profile core
Stores stable identity and preference data such as:
- full name
- default language
- headline options
- target roles
- markets
- work models
- salary strategy

### Communication rules
Stores how the system should write.

Examples:
- tone
- style
- must-not rules
- certification usage rules
- approval-first behavior

### Job-fit preferences
Stores what counts as a good or bad fit.

Examples:
- positive signals like transparency and growth
- negative signals like disorganization or poor culture

### Learning style
Stores the preferred teaching format.

Examples:
- big picture first
- examples before deeper theory
- step-by-step explanations
- analogies and Q&A scenarios

## Retrieval chunk strategy

The current chunk file mixes several chunk types:
- profile overview chunks
- experience chunks
- project chunks
- certification highlight chunks

This is enough for an MVP, but a stronger production version should add metadata such as:
- `namespace`
- `chunk_type`
- `role_family`
- `language`
- `verified`
- `version`
- `created_at`
- `use_by_default`

## Example chunk shape

```json
{
  "id": "exp_2",
  "label": "CanAide - RPA Team Lead",
  "source": "CV/LinkedIn",
  "text": "Led automation initiatives addressing integration with health systems...",
  "tags": ["uipath", "rpa", "leadership", "health systems"]
}
```

## Why structured memory matters here

Some information should not rely only on semantic retrieval.

Examples:
- salary strategy
- preferred language
- tone rules
- “do not invent facts” guardrail
- job-fit preferences

Those belong in structured data because they are policy-like and should apply consistently.

## Current memory boundaries

### Well-supported today
- core profile facts
- role modes
- experiences
- main projects
- key certifications
- writing preferences
- learning preferences
<<<<<<< HEAD

### Not fully implemented yet
- recruiter conversation memory
- job application history
- approved draft history
- interview notes
- multi-document ingestion
- personal-story memory segmentation

## Recommended future data model additions

1. `generated_outputs`
   - draft text
   - request type
   - timestamp
   - profile mode
   - approval state

2. `approval_log`
   - item id
   - approver
   - approved at
   - final sent version

3. `job_descriptions`
   - company
   - title
   - raw description
   - parsed metadata
   - fit score history

4. `conversation_memory`
   - recruiter threads
   - interview prep notes
   - clarified preferences

5. `document_ingestion`
   - file metadata
   - extracted chunks
   - embedding status
   - source versioning
=======
- **generated outputs** (drafts with approval state)
- **approval logs** (who approved/rejected what and when)
- **job descriptions** (parsed and scored for fit analysis)
- **recruiter conversation memory** (threads and context)
- **document ingestion** (file metadata and chunks)
- **multi-document knowledge base** (text and file uploads)
- **personal story memory segmentation** (project and experience notes)

### Per-User Workspace Storage

All user-generated data now lives in `data/runtime/users/<user_id>/`:

**Workflow Outputs:**
- `generated_outputs.json` — All generated drafts (job fit, recruiter reply, cover letter, study) with request/response payloads
- `drafts.json` — Shorter index of pending/approved/rejected drafts

**Knowledge Base:**
- `user_chunks.json` — Ingested documents with rich metadata (source, type, tags, role_family, language, verified)
- `job_descriptions.json` — Parsed job postings with metadata for fit analysis
- `conversation_memory.json` — Recruiter threads and interview context
- `document_ingestion.json` — File upload history with extraction metadata

**Configuration:**
- `profile_overrides.json` — User customization (profile modes, preferences, tone rules)
- `presets.json` — Saved workflow configurations (job fit focus areas, recruiter tone/key_points, cover letter motivation/tone)

**Quality & Compliance:**
- `approval_log.json` — Approval/rejection decisions with timestamps, rationales, and final versions
- `feedback.json` — User quality feedback (good/needs_rewrite/too_generic/too_ai_sounding) per workflow result
- `observability.json` — Recent traces with duration, status, endpoint
- `audit_log.json` — Structured audit events (who, what, when, why) for compliance

### Seed vs. User Workspaces

**Seed Data** (`data/seed/`):
- Shared across all users
- Gustavo's baseline profile, skills, experiences, projects, certifications
- Pre-loaded knowledge chunks
- Read-only for consistency

**User Workspaces** (`data/runtime/users/<user_id>/`):
- Isolated per user
- User's ingested documents (recruiter threads, project notes, study materials)
- User's draft history with approval decisions
- User's presets and customizations
- User's quality feedback for continuous improvement
- No cross-user data leakage
>>>>>>> origin/Custumize-Prompt_pages

## Recommended Pinecone metadata evolution

The current sync stores a minimal schema. A better production schema would include more filterable fields.

Suggested record metadata:

```json
{
  "source": "cv",
  "label": "CanAide - RPA Team Lead",
  "chunk_type": "experience",
  "role_family": "rpa",
  "verified": true,
  "language": "en"
}
```

This would allow tighter retrieval later for things like:
- AI-only roles
- recruiter-only outputs
- study-only content
- high-confidence chunks only
