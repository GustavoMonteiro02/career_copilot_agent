from typing import Any

from pydantic import BaseModel


class GeneratedOutputRecord(BaseModel):
    id: str
    request_type: str
    title: str
    draft_text: str | None = None
    timestamp: str
    updated_at: str
    profile_mode: str
    approval_state: str
    draft_id: str | None = None
    trace_id: str | None = None
    request_payload: dict[str, Any]
    response_payload: dict[str, Any]


class ApprovalLogRecord(BaseModel):
    id: str
    item_id: str
    approver: str | None = None
    approved_at: str
    approval_state: str
    notes: str | None = None
    final_sent_version: str | None = None
    trace_id: str | None = None


class JobDescriptionRecord(BaseModel):
    id: str
    company: str | None = None
    title: str
    raw_description: str
    parsed_metadata: dict[str, Any]
    fit_score_history: list[dict[str, Any]]
    created_at: str
    updated_at: str


class ConversationMemoryRecord(BaseModel):
    id: str
    memory_type: str
    label: str
    content: str
    metadata: dict[str, Any]
    created_at: str


class DocumentIngestionRecord(BaseModel):
    id: str
    document_id: str
    label: str
    source_type: str
    document_type: str
    language: str
    tags: list[str]
    chunk_count: int
    chunk_ids: list[str]
    extracted_text_length: int
    embedding_status: str
    status: str
    version: int
    created_at: str
    updated_at: str


class AuditLogRecord(BaseModel):
    id: str
    timestamp: str
    category: str
    action: str
    actor: str | None = None
    status: str
    trace_id: str | None = None
    metadata: dict[str, Any]
