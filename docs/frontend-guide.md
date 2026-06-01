<<<<<<< HEAD
# Frontend guide

## Sign up and login

The sidebar includes:

- a **Sign up** form
- a **Log in** form
- a **Log out** button
- optional service token settings for advanced admin/API use

Normal browser use should rely on sign-up + login, not on manually pasted bearer tokens.

## Protected data loading

After login, the frontend automatically loads:

- provider status
- profile
- documents
- drafts
- presets
- observability where permitted

If the logged-in account is not `owner` or `admin`, some admin-only diagnostics may remain unavailable while the normal user workflows still work.
=======
# Frontend Guide

## Authentication

### Sign Up & Login

The sidebar includes:
- **Sign up** form — Create a new account
- **Log in** form — Sign in with username/email + password
- **Log out** button — End your session
- Optional service token settings for advanced admin/API use

**Best practice:** Use normal sign-up + login for browser use, not manually pasted bearer tokens.

### First-Time Users

The first user to sign up becomes the `owner` and can access admin features. Later users default to the `user` role and can only access their own workspace.

## Workflows

### Job Fit Analysis

**Panel:** "Job Fit Analysis"

Analyze a job posting against your profile:

1. Paste the **job title**, **company**, and full **job description**
2. (Optional) Specify a **focus area** (e.g., "automation", "growth", "team leadership") to refine how the system weighs its analysis
3. (Optional) Specify a **desired outcome** (e.g., "growth potential", "work-life balance", "technical depth") to further customize the scoring
4. Select your **profile mode** (defaults to "Senior RPA Engineer")
5. Click **"Get Job Fit Analysis"**

The system returns:
- **Numeric score** (0-100) and **rating** (red/yellow/green)
- **Recommended action** — Whether to pursue, explore, or skip
- **Matched strengths** — How your profile aligns with the role
- **Matched skills, experiences, and projects** — Specific evidence from your knowledge base
- **Gaps or questions** — What's missing or unclear
- **Positive and negative signals** — Culture and work style indicators
- **Recruiter angle** — How to position yourself in a reply
- **Detailed score breakdown** — Weighted scoring across 7 dimensions
- **Sources used** — Which profile documents were matched

### Recruiter Reply

**Panel:** "Recruiter Reply Drafting"

Generate a professional reply to a recruiter message:

1. Paste the **recruiter's message** (full context appreciated)
2. Paste the **job title** and **company name**
3. Select a **tone**:
   - `Professional` — Formal, clear, direct
   - `Warm and conversational` — Human, friendly, approachable
   - `Direct` — Confident, focused, concise
4. Select an **application type**:
   - `Initial outreach` — First time hearing about this role
   - `Follow-up` — Re-engaging after previous contact
   - `Candidate response` — Replying to a specific offer or request
5. (Optional) Provide **key points** to emphasize (e.g., "UiPath experience, AI projects, team leadership")
6. Select your **profile mode**
7. Click **"Generate Recruiter Reply"**

The system returns:
- **Draft reply** — Ready to copy/paste or edit
- **Rationale** — Why the system chose this tone and content
- **Evidence map** — Which profile elements were used
- **Follow-up questions** — Things to clarify before responding
- **Approval status** — Draft saved as "pending" for later review

### Cover Letter

**Panel:** "Cover Letter Generation"

Create a personalized cover letter:

1. Paste the **job title**, **company**, and full **job description**
2. Select a **tone**:
   - `Professional` — Formal, traditional structure
   - `Warm and conversational` — Personal, engaging voice
   - `Direct` — Confident, impact-focused
3. (Optional) Explain your **motivation** (e.g., "Strong interest in automation leadership", "Excited about this team's AI direction")
4. (Optional) Provide **key points** to highlight (e.g., "UiPath expertise, 5+ years automation, mentoring experience")
5. Select your **profile mode**
6. Click **"Generate Cover Letter"**

The system returns:
- **Draft letter** — Ready to personalize further and submit
- **Rationale** — How your profile was matched to the role
- **Evidence map** — Sources and experiences referenced
- **Missing information** — What's not in the job description that you'd want to confirm
- **Approval status** — Draft saved as "pending" for later review

### Study & Learning

**Panel:** "Study & Learning"

Get learning resources on a topic:

1. Enter a **topic** (e.g., "LLM fine-tuning", "RPA best practices")
2. (Optional) Check **"Include Quiz"** for self-assessment questions
3. Select your **profile mode** (for contextual relevance)
4. Click **"Get Explanation"**

The system returns:
- **Big picture** — Overview of the topic
- **Examples** — Real-world applications
- **Theory** — Key concepts and principles
- **Step-by-step guide** — How-to instructions
- **Analogies** — Simplified mental models
- **Q&A scenarios** — Common questions answered
- **(Optional) Quiz** — Self-assessment questions with answers

## Knowledge Management

### Documents

**Panel:** "Knowledge & Admin"

Manage your knowledge base:

1. **View documents** — All ingested files and text chunks listed with metadata
2. **Add text** — Paste a document (project notes, recruiter thread, etc.)
   - Provide a **label**, **source type**, **document type**, and optional **tags**
   - Click **"Ingest Text"**
3. **Upload file** — Upload PDF, DOCX, TXT, or Markdown
   - Select a file, enter metadata, and click **"Upload"**
4. **Archive** — Temporarily remove a document from active retrieval
5. **Restore** — Bring an archived document back
6. **Delete** — Permanently remove a document

### Presets & Templates

**Panel:** "Presets & Templates"

Save and reuse workflow configurations:

1. **Save preset** — After completing a workflow, click **"Save as Preset"**
   - Name your preset (e.g., "Warm tech recruiter reply")
   - All workflow settings and custom fields are saved
2. **Load preset** — Click a saved preset to auto-populate all form fields
3. **Delete preset** — Remove a preset you no longer need

## Draft & Approval

**Panel:** "Drafts & Approvals"

Manage generated drafts:

1. **View drafts** — All generated job fit analyses, recruiter replies, and cover letters
   - Status: `pending`, `approved`, `rejected`
   - Timestamps and custom options displayed
2. **Approve draft** — Accept a draft and mark it ready to use
3. **Reject draft** — Discard a draft and provide feedback on what needs improvement
4. **Export draft** — Download as text file for offline editing or printing

## Feedback

**Panel:** "Feedback & Quality"

Help the system improve:

After any workflow completes, you can submit feedback:

1. Select a **feedback category**:
   - `Good` — Result was helpful and ready to use
   - `Needs rewrite` — Good direction but needs significant changes
   - `Too generic` — Lacks personalization or specificity
   - `Too AI-sounding` — Reads like AI output, not human voice
2. (Optional) Add **notes** explaining what worked or what should improve
3. Click **"Submit Feedback"**

This feedback trains future improvements while respecting your privacy.

## Admin Features

*Available to owner and admin accounts only.*

### Provider Status

View the health and configuration of all providers:
- **LLM** — Active provider (Gemini, OpenAI, Groq), model, and health
- **Pinecone** — Index name, host, and connectivity status
- **Retrieval mode** — Hybrid, local-only, or Pinecone-only

### Observability Dashboard

View system health and usage:
- **Recent traces** — Last 10 requests with duration and status
- **Recent audit events** — Draft approvals, feedback submissions, document ingestions
- **Entity counts** — Total users, drafts, and ingested documents

### Pinecone Sync

Manually sync your knowledge base to Pinecone for cloud-based retrieval.
>>>>>>> origin/Custumize-Prompt_pages
