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

<<<<<<< HEAD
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
=======
- `GET /health/live` — Liveness probe (always 200)
- `GET /health/ready` — Readiness probe (checks dependencies)

## Workflow Endpoints

### Job Fit Analysis

**`POST /job-fit/analyze`**

Score a job posting against the user's profile and career preferences.

Request:
```json
{
  "job_title": "Senior RPA Engineer",
  "company": "Acme Corp",
  "description": "We are looking for an experienced RPA engineer with...",
  "focus_area": "automation",
  "desired_outcome": "growth potential",
  "language": "en",
  "profile_mode": "Senior RPA Engineer"
}
```

Response:
```json
{
  "meta": {
    "mode": "career",
    "profile_mode": "Senior RPA Engineer",
    "trace_id": "uuid",
    "llm_provider": "gemini",
    "llm_model": "gemini-2.5-flash"
  },
  "numeric_score": 82,
  "rating": "green",
  "recommended_action": "Strong fit. Prioritize this role and reply quickly.",
  "confidence": "high",
  "matched_strengths": [
    "Strong RPA and automation background with UiPath delivery experience.",
    "Relevant AI and agent engineering foundation...",
    "Experience translating business requirements into implementation tasks."
  ],
  "matched_skills": ["UiPath", "Python", "Automation", "AI", ".."],
  "matched_experiences": [
    "CanAide — Senior RPA Engineer",
    "EPAM — Software Engineer"
  ],
  "matched_projects": [
    "UiPath Automation Suite - E-Invoice Processing",
    "AI Learning & Certifications"
  ],
  "gaps_or_open_questions": [
    "Salary range is not explicit.",
    "Work model is not explicit."
  ],
  "positive_signals": ["hybrid", "growth", "ownership"],
  "negative_signals": [],
  "recruiter_angle": "Position the profile around Senior RPA Engineer with practical delivery across automation, AI, and software engineering breadth. Highlight experience in CanAide and EPAM. Then ask for salary range, delivery expectations, and team maturity details.",
  "rationale": "Score reflects weighted alignment across role and technology, seniority, culture, work model clarity, salary transparency, and growth potential...",
  "score_breakdown": [
    {
      "label": "Role and technology alignment",
      "score": 28,
      "max_score": 30,
      "notes": ["UiPath", "automation", "Python", "AI"]
    }
  ],
  "sources_used": [
    {
      "id": "chunk-123",
      "label": "CanAide — Senior RPA Engineer",
      "source": "profile.json",
      "excerpt": "Led UiPath automation initiatives...",
      "document_type": "experience",
      "document_id": "seed/profile.json",
      "tags": ["uipath", "automation", "delivery"]
    }
  ]
}
```

### Recruiter Reply

**`POST /writing/recruiter-reply`**

Generate a professional reply to a recruiter message.

Request:
```json
{
  "recruiter_message": "Hi Gustavo, we have an exciting Senior RPA Engineer opportunity...",
  "job_title": "Senior RPA Engineer",
  "company": "Acme Corp",
  "tone": "warm and conversational",
  "application_type": "initial outreach",
  "key_points": "UiPath delivery, team collaboration, AI interest",
  "language": "en",
  "profile_mode": "Senior RPA Engineer",
  "template_draft": null
}
```

Response:
```json
{
  "meta": {
    "mode": "career",
    "profile_mode": "Senior RPA Engineer",
    "trace_id": "uuid",
    "llm_provider": "gemini",
    "llm_model": "gemini-2.5-flash"
  },
  "draft": "Hi, thanks for reaching out! I appreciate the opportunity and would love to learn more. My background spans automation, software engineering, and AI-related work, with emphasis on Senior RPA Engineer. The Senior RPA Engineer opportunity sounds interesting at Acme Corp. Key strengths to highlight: UiPath delivery, team collaboration, AI interest...",
  "rationale": "Reply stayed warm and human, grounded the message in retrieved profile evidence, and applied the salary strategy only when compensation was mentioned. A real LLM draft was used with retrieval-grounded context. Profile mode 'Senior RPA Engineer' was applied. The output was saved as a pending approval draft for human review.",
  "evidence_map": [
    "CanAide: Led comprehensive UiPath automation projects...",
    "EPAM: Collaborated with cross-functional teams...",
    "AI/ML: Active learning in latest generative AI technologies..."
  ],
  "follow_up_questions": [],
  "approval": {
    "draft_id": "draft-456",
    "status": "pending"
  },
  "sources_used": [...]
}
```

### Cover Letter

**`POST /writing/cover-letter`**

Create a personalized cover letter.

Request:
```json
{
  "job_title": "Senior RPA Engineer",
  "company": "Acme Corp",
  "description": "We are looking for a Senior RPA Engineer with 5+ years of experience...",
  "tone": "professional",
  "motivation": "Strong alignment with automation leadership and AI evolution",
  "key_points": "UiPath, AI agents, team mentoring",
  "language": "en",
  "profile_mode": "Senior RPA Engineer",
  "template_draft": null
}
```

Response:
```json
{
  "meta": {...},
  "draft": "Dear Hiring Team,\n\nI am writing to express my interest in the Senior RPA Engineer role at Acme Corp. My background combines software engineering, intelligent automation, and AI-related work, with hands-on experience across backend, mobile, RPA, and technical delivery. I am particularly aligned with the Senior RPA Engineer angle for this role. I am especially motivated by strong alignment with automation leadership and AI evolution. Key points I want to highlight include: UiPath, AI agents, team mentoring...",
  "rationale": "Cover letter stays punchy, avoids unsupported claims, and emphasizes breadth across automation, software engineering, and AI. A retrieval-grounded LLM draft was used. Profile mode 'Senior RPA Engineer' was applied. The output was saved as a pending approval draft for review.",
  "evidence_map": [...],
  "missing_information": [
    "Salary range not visible in the job description.",
    "Work model not explicit in the job description."
  ],
  "approval": {
    "draft_id": "draft-789",
    "status": "pending"
  },
  "sources_used": [...]
}
```

### Study/Explanation

**`POST /study/explain`**

Explain a topic with learning resources.

Request:
```json
{
  "topic": "LLM fine-tuning techniques",
  "include_quiz": true,
  "language": "en",
  "profile_mode": "Senior RPA Engineer"
}
```

Response:
```json
{
  "meta": {...},
  "big_picture": "LLM fine-tuning is the process of adapting pre-trained language models to specific tasks or domains...",
  "examples": [
    "Fine-tuning BERT for sentiment analysis",
    "Adapting GPT-3 for customer support classification",
    "Domain-specific model training with company data"
  ],
  "theory": [
    "Transfer learning principles in deep learning",
    "Loss functions and optimization techniques",
    "Regularization to prevent overfitting"
  ],
  "step_by_step": [
    "1. Prepare your training dataset with labeled examples",
    "2. Choose a base model and tokenizer",
    "3. Define the fine-tuning objective and loss function",
    "4. Train on your data with appropriate learning rates",
    "5. Validate on a held-out test set",
    "6. Iterate on hyperparameters for improvement"
  ],
  "analogies": [
    "Like a sculptor refining a rough stone into a detailed statue",
    "Like customizing a suit by tailoring it to fit your measurements"
  ],
  "qa_scenarios": [
    {
      "question": "Why is fine-tuning better than training from scratch?",
      "answer": "Transfer learning leverages pre-trained knowledge, requiring less data and compute..."
    }
  ],
  "quiz": [
    {
      "question": "What is the main benefit of using a pre-trained model?",
      "options": [
        "It comes with labeled data",
        "It has learned general language patterns from large corpora",
        "It is always faster than any alternative"
      ],
      "answer": "It has learned general language patterns from large corpora"
    }
  ],
  "rationale": "Explanation focused on practical fine-tuning patterns relevant to the Senior RPA Engineer profile..."
}
```

## Knowledge Management

### Text Ingestion

**`POST /ingestion/text`**

Add text content to the knowledge base.

Request:
```json
{
  "label": "Project Notes — CanAide Automation",
  "text": "Full document text here...",
  "source_type": "project_notes",
  "document_type": "project_notes",
  "tags": "projects, automation, delivery"
}
```

Response:
```json
{
  "success": true,
  "document_id": "doc-123",
  "chunks_created": 5,
  "message": "Document ingested successfully"
}
```

### File Upload

**`POST /ingestion/upload`**

Upload a file to the knowledge base. Multipart form data.

Supported formats: PDF, DOCX, TXT, MD

Request:
```
Content-Type: multipart/form-data
file: <binary file>
label: Project Notes
source_type: project_notes
document_type: project_notes
tags: projects, automation
```

### Document Management

**`GET /documents`**

List all ingested documents with metadata.

Response:
```json
{
  "documents": [
    {
      "id": "doc-123",
      "label": "Project Notes — CanAide",
      "source_type": "project_notes",
      "document_type": "project_notes",
      "created_at": "2026-06-01T12:00:00Z",
      "chunk_count": 5,
      "status": "active",
      "tags": ["projects", "automation"]
    }
  ]
}
```

**`POST /documents/{id}/archive`**

Archive a document (keeps it but removes from active retrieval).

**`POST /documents/{id}/restore`**

Restore an archived document.

**`DELETE /documents/{id}`**

Permanently delete a document.

## Draft & Approval Workflow

### List Drafts

**`GET /drafts`**

List all drafts with current status.

Response:
```json
{
  "drafts": [
    {
      "id": "draft-456",
      "kind": "recruiter_reply",
      "title": "Recruiter reply — Senior RPA Engineer at Acme Corp",
      "status": "pending",
      "created_at": "2026-06-01T10:30:00Z",
      "input_payload": {...},
      "output_payload": {
        "draft": "Hi, thanks for reaching out...",
        "rationale": "...",
        "sources_used": [...]
      }
    }
  ]
}
```

### Approval

**`POST /drafts/{id}/approve`**

Mark a draft as approved.

Request (optional):
```json
{
  "notes": "Looks good, will send this reply."
}
```

**`POST /drafts/{id}/reject`**

Mark a draft as rejected.

Request (optional):
```json
{
  "reason": "Too formal, needs more personal touch"
}
```

## Feedback

**`POST /feedback`**

Submit quality feedback on a workflow result.

Request:
```json
{
  "workflow": "recruiter",
  "result_id": "trace-uuid",
  "category": "good",
  "notes": "Great tone and evidence. Sent as-is."
}
```

Categories:
- `good` — Result was helpful and ready to use
- `needs_rewrite` — Good direction but needs significant changes
- `too_generic` — Lacks personalization or specificity
- `too_ai_sounding` — Reads like AI output, not human

## Presets & Templates

### List Presets

**`GET /presets`**

List all saved presets grouped by workflow kind.

Response:
```json
{
  "presets": [
    {
      "id": "preset-123",
      "kind": "recruiter",
      "name": "Warm & Conversational",
      "description": "Standard warm replies to tech recruiter outreach",
      "payload": {
        "tone": "warm and conversational",
        "application_type": "initial outreach",
        "key_points": "UiPath, AI, collaboration",
        "template_draft": "Hi {{company}}, thanks for reaching out..."
      }
    }
  ]
}
```

### Save Preset

**`POST /presets`**

Save a new preset or update existing one.

Request:
```json
{
  "kind": "recruiter",
  "name": "Standard Reply Template",
  "description": "Quick replies to tech recruiter outreach",
  "payload": {
    "tone": "warm and conversational",
    "application_type": "initial outreach",
    "key_points": "UiPath, AI, collaboration",
    "template_draft": "Hi {{company}}, thanks for reaching out..."
  }
}
```

### Delete Preset

**`DELETE /presets/{id}`**

Remove a saved preset.

## Admin Routes

### Provider Status

**`GET /admin/status`** (admin-only)

Get configuration and health of all providers (LLM, Pinecone, etc).

Response:
```json
{
  "llm_enabled": true,
  "llm_provider": "gemini",
  "llm_model": "gemini-2.5-flash",
  "llm_health": "healthy",
  "pinecone_enabled": true,
  "pinecone_index": "career-copilot",
  "pinecone_host_known": true,
  "pinecone_health": "healthy",
  "retrieval_mode": "hybrid"
}
```

### Pinecone Sync

**`POST /admin/pinecone/sync`** (admin-only)

Manually sync user's knowledge base to Pinecone.

Response:
```json
{
  "success": true,
  "records_synced": 42,
  "duration_seconds": 3.2
}
```

### Observability

**`GET /admin/observability/summary`** (admin-only)

Get observability dashboard data (recent traces, audit events, entity counts).

Response:
```json
{
  "recent_traces": [
    {
      "trace_id": "uuid",
      "timestamp": "2026-06-01T12:00:00Z",
      "duration_ms": 450,
      "status": "success",
      "endpoint": "/job-fit/analyze"
    }
  ],
  "recent_audit_events": [
    {
      "event_type": "draft_approved",
      "timestamp": "2026-06-01T11:50:00Z",
      "actor": "user-123",
      "details": {"draft_id": "draft-456"}
    }
  ],
  "entity_counts": {
    "total_users": 5,
    "total_drafts": 23,
    "total_ingested_documents": 12
  }
}
```

## Error Handling

All endpoints return appropriate HTTP status codes:
- `200 OK` — Request succeeded
- `201 Created` — Resource created
- `400 Bad Request` — Invalid input
- `401 Unauthorized` — Authentication required
- `403 Forbidden` — Insufficient permissions
- `404 Not Found` — Resource not found
- `500 Internal Server Error` — Server error

Error responses include a `detail` field with explanation:
```json
{
  "detail": "Job description must be at least 20 characters"
}
```
>>>>>>> origin/Custumize-Prompt_pages
- `GET /admin/generated-outputs`
- `GET /admin/approval-log`
- `GET /admin/job-descriptions`
- `GET /admin/conversation-memory`
- `GET /admin/document-ingestion`
- `GET /admin/audit-log`
