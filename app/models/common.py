from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field


class SourceItem(BaseModel):
    id: str
    label: str
    source: str
    excerpt: str
    document_id: str | None = None
    source_type: str | None = None
    document_type: str | None = None
    chunk_type: str | None = None
    role_family: str | None = None
    verified: bool | None = None
    language: str | None = None
    tags: list[str] = []
    score: float | None = None


class StandardResponseMeta(BaseModel):
    mode: str = Field(description='Career mode or study mode.')
    profile_mode: str = Field(description='Selected profile emphasis for the generation.')
    trace_id: str | None = Field(default=None, description='Optional workflow trace id for auditability.')
    generated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    llm_provider: str | None = None
    llm_model: str | None = None


class ScoreComponent(BaseModel):
    label: str
    score: int
    max_score: int
    notes: list[str] = []


class ApprovalInfo(BaseModel):
    draft_id: str
    status: str


class GenericListResponse(BaseModel):
    items: list[dict[str, Any]]
