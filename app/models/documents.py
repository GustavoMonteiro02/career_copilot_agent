from pydantic import BaseModel, Field


class DocumentIngestTextRequest(BaseModel):
    label: str
    text: str = Field(min_length=20)
    source_type: str = 'manual'
    document_type: str = 'general_note'
    language: str = 'en'
    tags: list[str] = []
    auto_sync_pinecone: bool = False


class DocumentRecord(BaseModel):
    document_id: str
    label: str
    source: str
    source_type: str | None = None
    document_type: str | None = None
    language: str | None = None
    status: str = 'active'
    chunk_count: int
    tags: list[str] = []
    preview: str | None = None
    created_at: str | None = None
    embedding_status: str | None = None


class DocumentIngestResponse(BaseModel):
    document_id: str
    label: str
    source: str
    chunks_created: int
    auto_synced_to_pinecone: bool


class DocumentListResponse(BaseModel):
    documents: list[DocumentRecord]


class DocumentActionResponse(BaseModel):
    document_id: str
    status: str
    message: str
