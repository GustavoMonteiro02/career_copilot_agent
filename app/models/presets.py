from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field


class PresetRecord(BaseModel):
    id: str
    kind: str
    name: str
    description: str | None = None
    payload: dict[str, Any]
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class PresetListResponse(BaseModel):
    presets: list[PresetRecord]


class PresetCreateRequest(BaseModel):
    kind: str
    name: str
    description: str | None = None
    payload: dict[str, Any]
