# Roadmap and Limitations

## What the project already does well

- clean backend structure for a personal career copilot
- optional external LLM support with deterministic fallback
- optional Pinecone integration with keyword fallback
- grounded outputs with rationale and sources
- built-in frontend for the main workflows
- profile customization without editing seed files directly
- runtime ingestion and cleanup of documents
- approvals, templates, and reusable presets
- observability summary with traces and audit events
- optional bearer-token authentication
- per-user runtime storage instead of a single shared override file

## Current limitations

### 1. Lightweight auth model
Auth is intentionally simple: bearer token plus user/workspace selection. It is enough for local and portfolio use, but not a full production IAM system.

### 2. No external database yet
Runtime state is still JSON-backed. The data model is richer now, but it still lives in local files rather than Postgres or another database.

### 3. Pinecone sync is broad
The sync pushes all currently active chunks. It does not yet do selective remote deletes or advanced namespace partitioning by task/workflow.

### 4. Deterministic scoring remains heuristic
The job-fit analyzer is clearer and more explainable than a black-box scorer, but it is still rule-based rather than learned from labeled data.

### 5. LangGraph is still optional scaffolding
The project is now more agent-shaped, especially with approvals and observability, but the full durable graph runtime is not yet the main orchestration path.

## Implemented data-model additions

These now exist as persistent runtime stores:

1. `generated_outputs.json`
   - draft text
   - request type
   - timestamp
   - profile mode
   - approval state

2. `approval_log.json`
   - item id
   - approver
   - approved at
   - final sent version

3. `job_descriptions.json`
   - company
   - title
   - raw description
   - parsed metadata
   - fit score history

4. `conversation_memory.json`
   - recruiter threads
   - clarified preferences
   - other interaction memory entries

5. `document_ingestion.json`
   - file/document metadata
   - extracted chunks
   - embedding status
   - source versioning marker

## Suggested next steps

### Small, high-value improvements
1. Add pinned knowledge so core CV/project chunks rank higher.
2. Add rewrite variants such as “safer” vs “stronger”.
3. Add result history search.
4. Add better export bundles with rationale and sources together.

### Production-shaping steps
1. Move runtime JSON stores into a database.
2. Add selective Pinecone cleanup and per-workflow namespaces.
3. Add richer auth with per-user roles and session management.
4. Add evaluation cases and automated regression tests for outputs.

### Agent-platform steps
1. Move orchestration into a durable LangGraph flow.
2. Add approval-aware nodes before external send actions.
3. Add Gmail/LinkedIn/calendar integrations after approval.
4. Add workflow routing based on user intent and retrieved context.
