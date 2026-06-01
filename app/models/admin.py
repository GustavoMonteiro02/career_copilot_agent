from typing import Any

from pydantic import BaseModel


class ProviderStatusResponse(BaseModel):
    llm_enabled: bool
    llm_provider: str
    llm_model: str
    pinecone_enabled: bool
    pinecone_index: str
    pinecone_namespace: str
    pinecone_host_known: bool
    auth_enabled: bool
    user_id: str
    chunk_count: int
    draft_count: int
    generated_output_count: int
    approval_count: int
    feedback_count: int


class PineconeSyncResponse(BaseModel):
    index: str
    host: str | None = None
    namespace: str
    records_upserted: int


class ObservabilitySummaryResponse(BaseModel):
    user_id: str
    metrics: dict[str, Any]
    recent_traces: list[dict[str, Any]]
    recent_audit_events: list[dict[str, Any]]
    counts: dict[str, int]


class AdminSettingsResponse(BaseModel):
    app_name: str
    app_env: str
    auth_enabled: bool
    users_open_signup: bool
    session_ttl_hours: int
    session_cookie_name: str
    admin_roles: list[str]
    owner_emails: list[str]
    owner_usernames: list[str]
    use_llm: bool
    llm_provider: str
    llm_model: str
    use_pinecone: bool
    pinecone_index: str
    pinecone_namespace: str
    allowed_origins: list[str]
    allowed_hosts: list[str]
    max_upload_size_mb: int


class AdminUserWorkspaceResponse(BaseModel):
    user_id: str
    username: str | None = None
    email: str | None = None
    display_name: str | None = None
    role: str
    is_active: bool = True
    created_at: str | None = None
    last_login_at: str | None = None
    document_count: int = 0
    active_document_count: int = 0
    draft_count: int = 0
    generated_output_count: int = 0
    approval_count: int = 0
    feedback_count: int = 0
