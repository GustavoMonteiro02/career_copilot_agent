# Customization Guide

Career Copilot Agent provides rich customization options for all career workflows, allowing you to fine-tune results for your specific needs.

## Job Fit Analysis Customization

### Focus Area

The **focus area** parameter lets you direct the analysis toward what matters most to you:

**Examples:**
- `"automation"` — Emphasize how the role aligns with your automation expertise
- `"growth potential"` — Prioritize learning opportunities and skill expansion
- `"team leadership"` — Focus on mentoring and team structure
- `"AI/ML integration"` — Highlight AI adoption and innovation
- `"work-life balance"` — Assess flexibility and workload sustainability

When provided, the focus area affects:
- Retrieval weighting — Documents matching your focus get higher priority
- Scoring rationale — The explanation emphasizes your specified dimension
- Recruiter angle — Suggestions highlight how to position this focus

### Desired Outcome

The **desired outcome** parameter complements focus area to clarify what success looks like:

**Examples:**
- `"deepen expertise"` — Role should expand your technical depth
- `"broaden perspective"` — Role should expose you to new domains
- `"increase responsibility"` — Role should offer leadership growth
- `"stable income"` — Role should prioritize salary transparency and security
- `"remote-friendly"` — Role should support distributed work

The desired outcome influences:
- Gap identification — What's missing that would make this role ideal
- Positive signals detection — Culture indicators aligned with your outcome
- Follow-up question prioritization — Most important clarifications to seek

### Combined Usage

Use focus area + desired outcome together for precise analysis:

```json
{
  "job_title": "Staff Software Engineer",
  "company": "Tech Startup",
  "description": "...",
  "focus_area": "AI/ML",
  "desired_outcome": "deepen expertise",
  "language": "en",
  "profile_mode": "Senior RPA Engineer"
}
```

This tells the system: *"How well does this Staff Engineer role let me deepen my AI/ML expertise?"*

## Recruiter Reply Customization

### Tone

Three distinct tones shape the personality and formality of your reply:

#### Professional
- Formal, clear, direct communication
- Traditional greeting and closing
- Structured paragraphs with clear logic flow
- Best for: Corporate environments, initial outreach, formal contexts
- Starter: "Dear [Recruiter],\n\nThank you for considering me..."

#### Warm and Conversational
- Human, friendly, approachable tone
- Natural pacing and conversational flow
- Shows personality while remaining professional
- Best for: Tech-forward companies, relaxed cultures, building rapport
- Starter: "Hi [Name], thanks for reaching out!..."

#### Direct
- Confident, focused, concise
- Gets to the point quickly
- Shows decisiveness and clarity
- Best for: Fast-moving startups, senior roles, when time is limited
- Starter: "Thanks for the opportunity. I'm interested because..."

### Application Type

Context shapes the message structure and opening:

#### Initial Outreach
- Used when you're first hearing about the opportunity
- Opens with genuine interest in the role/company
- Asks for more context before committing
- Body: Highlights alignment and key experiences
- Closing: Expresses willingness to discuss further

#### Follow-up
- Used when re-engaging after previous contact
- References the prior conversation
- Shows continued interest despite time passed
- Body: Reinforces key points and any new developments
- Closing: Proposes concrete next step (call, video, etc.)

#### Candidate Response
- Used when replying to a specific offer or request
- Addresses the offer/request directly
- Shows you've reviewed the details carefully
- Body: Discusses how you can meet their needs
- Closing: Confirms next steps and timeline

### Key Points

The **key points** parameter lets you highlight specific achievements and attributes:

**Format:**
- Comma-separated list of things you want emphasized
- Include skills, achievements, and differentiators

**Examples:**
```
"UiPath automation, 8+ years delivery, mentoring juniors"
"Full-stack Python, 5+ years startups, product thinking"
"AI agent development, published research, community leadership"
```

When provided, key points are:
- Inserted into the reply body with context
- Drawn from your knowledge base for supporting evidence
- Positioned prominently in the opening or closing

### Combined Usage

```json
{
  "recruiter_message": "Hi, we have a great opportunity for a senior engineer...",
  "job_title": "Principal Engineer",
  "company": "Acme Corp",
  "tone": "warm and conversational",
  "application_type": "initial outreach",
  "key_points": "AI agents, 10+ years experience, technical mentoring, open source",
  "language": "en",
  "profile_mode": "Senior RPA Engineer"
}
```

Result: A warm, human reply to a recruiter that opens conversationally, highlights your 4 key differentiators with evidence, and invites further discussion.

## Cover Letter Customization

### Tone

Same three options as recruiter replies:
- **Professional** — Formal, traditional CV cover letter style
- **Warm and conversational** — Personal essay style with voice
- **Direct** — Impact-focused, achievement-first approach

### Motivation

The **motivation** parameter explains why this specific role appeals to you:

**Strategic motivations:**
- `"Strong interest in automation leadership at scale"`
- `"Excited about building AI/ML systems with top talent"`
- `"Align with company's mission around accessibility"`

**Growth motivations:**
- `"Opportunity to transition from RPA to full-stack engineering"`
- `"Mentor next-gen of automation engineers"`
- `"Lead architecture decisions on greenfield project"`

**Cultural motivations:**
- `"Company culture emphasizes psychological safety and learning"`
- `"Remote-first team with async communication"`
- `"Commitment to diversity and inclusive hiring"`

The motivation is woven into the opening and body to create a coherent narrative.

### Key Points

Same as recruiter replies — highlight your strongest differentiators:

```json
{
  "job_title": "Principal Engineer",
  "company": "TechCorp",
  "description": "...",
  "tone": "warm and conversational",
  "motivation": "Excited about building world-class automation platform from scratch",
  "key_points": "10+ years RPA, Python/AI fluency, mentored 15+ engineers, architected enterprise systems",
  "language": "en",
  "profile_mode": "Senior RPA Engineer"
}
```

Result: A personalized cover letter that opens with your motivation, demonstrates each key point with evidence from your profile, and closes with confidence.

## Preset Saving & Reuse

Once you craft a customized workflow, save it as a **preset** for rapid reuse:

### Save a Recruiter Reply Preset
1. Fill out recruiter reply form with:
   - `tone: "warm and conversational"`
   - `application_type: "initial outreach"`
   - `key_points: "UiPath, AI, mentoring"`
2. Click **"Generate Recruiter Reply"**
3. After results display, click **"Save as Preset"**
4. Name it: `"Tech Recruiter - Warm Initial"`
5. Next time you get a similar recruiter message, load this preset to auto-populate all fields

### Save a Cover Letter Preset
1. Customize a cover letter with tone, motivation, key points
2. Generate and review the result
3. Save as preset: `"Principal Engineer - Career Growth Focus"`
4. Reuse for similar senior/principal roles with one click

### Preset Management
- **View all presets** in the "Presets & Templates" panel
- **Load preset** — Click to auto-populate form fields
- **Update preset** — Modify form, then save with same name to overwrite
- **Delete preset** — Remove presets you no longer need

## Knowledge Base Customization

Your results depend entirely on what's in your knowledge base. Customize it strategically:

### Ingestion Strategy

**What to ingest:**
- Project notes with business context and outcomes
- Recruiter threads showing your communication style
- Job descriptions you've accepted to show target roles
- Study notes and learning paths for education workflows
- Achievement summaries and metrics

**How to organize:**
- Use descriptive labels: `"CanAide - Senior RPA Engineer - Automation Systems"`
- Tag with relevant skills: `["uipath", "automation", "delivery", "leadership"]`
- Specify document type: `"project_notes"`, `"recruiter_thread"`, `"job_description"`, `"learning_notes"`
- Reference source: `"career_history"`, `"learning"`, `"external"`

### Metadata Impact

Rich metadata enables:
- Better retrieval matching during workflow runs
- Future filtering by role family, language, or verification status
- Pinecone cloud sync for advanced search patterns

## Language & Profile Mode Customization

All workflows support:

### Language
- Default: `"en"` (English)
- Also supported: `"pt"` (Portuguese), `"es"` (Spanish), etc.
- Affects response language and cultural appropriateness

### Profile Mode
- **Default:** `"Senior RPA Engineer"`
- **Alternative modes:** Create custom profile modes for different careers or roles
- **Impact:** Influences tone, skills emphasized, and role/company positioning

## Quality Feedback Loop

Provide feedback after each workflow to improve future results:

### Categories
- **Good** — Result was helpful and ready to use as-is
- **Needs rewrite** — Direction was right but execution needs work
- **Too generic** — Lacked personalization or specificity for this role
- **Too AI-sounding** — Felt like AI output instead of your authentic voice

Feedback directly influences:
- Future customization recommendations
- Retrieval weighting (what knowledge is most valuable)
- Template improvements
- Tone and style calibration

## Advanced: Combining Customizations

For maximum impact, layer customizations:

### Example 1: High-Risk, High-Reward Role Analysis
```json
{
  "job_title": "VP of Engineering",
  "company": "Series B Startup",
  "description": "...",
  "focus_area": "team leadership",
  "desired_outcome": "increase responsibility",
  "language": "en",
  "profile_mode": "Senior RPA Engineer"
}
```

Analysis will emphasize your mentoring experience, highlight leadership potential, and flag gaps in startup/VC domain.

### Example 2: Quick Tech Recruiter Reply
1. Save preset with: tone=warm, application_type=initial, key_points=[your top 3 skills]
2. Load preset for every similar incoming recruiter message
3. Generate reply in 30 seconds
4. Submit feedback to refine future replies

### Example 3: Consistent Cover Letter Voice
1. Create cover letter preset with: tone=professional, motivation=[your primary career goal]
2. Reuse across all applications to ensure consistent positioning
3. Adjust key_points per role
4. Submit feedback on tone/motivation performance