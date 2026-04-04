from datetime import datetime
from typing import Any

from pydantic import BaseModel


class DraftRecord(BaseModel):
    id: str
    kind: str
    status: str
    title: str
    created_at: datetime
    updated_at: datetime
    input_payload: dict[str, Any]
    output_payload: dict[str, Any]
    notes: str | None = None


class DraftDecisionRequest(BaseModel):
    notes: str | None = None


class DraftListResponse(BaseModel):
    drafts: list[DraftRecord]
