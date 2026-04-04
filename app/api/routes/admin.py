from fastapi import APIRouter, Depends, HTTPException

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.api.deps import get_admin_auth_context, get_orchestrator
from app.core.auth import AuthContext
from app.core.config import get_settings
from app.models.admin import (
    AdminSettingsResponse,
    AdminUserWorkspaceResponse,
    ObservabilitySummaryResponse,
    PineconeSyncResponse,
    ProviderStatusResponse,
)
from app.models.observability import ApprovalLogRecord, AuditLogRecord, ConversationMemoryRecord, DocumentIngestionRecord, GeneratedOutputRecord, JobDescriptionRecord
from app.repositories.auth_repository import get_auth_repository
from app.repositories.profile_repository import get_profile_repository
from app.services.retrieval import PineconeIntegrationError

router = APIRouter(prefix='/admin', tags=['admin'])


@router.get('/status', response_model=ProviderStatusResponse)
def provider_status(
    _admin: AuthContext = Depends(get_admin_auth_context),
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> ProviderStatusResponse:
    return orchestrator.get_provider_status()


@router.get('/settings', response_model=AdminSettingsResponse)
def admin_settings(_admin: AuthContext = Depends(get_admin_auth_context)) -> AdminSettingsResponse:
    return AdminSettingsResponse(**get_settings().public_admin_settings())


@router.get('/users', response_model=list[AdminUserWorkspaceResponse])
def list_users(_admin: AuthContext = Depends(get_admin_auth_context)) -> list[AdminUserWorkspaceResponse]:
    users = get_auth_repository().list_users()
    results: list[AdminUserWorkspaceResponse] = []
    for user in users:
        repo = get_profile_repository(str(user.get('user_id') or 'unknown'))
        documents = repo.list_documents(include_archived=True)
        results.append(
            AdminUserWorkspaceResponse(
                user_id=str(user.get('user_id')),
                username=user.get('username'),
                email=user.get('email'),
                display_name=user.get('display_name'),
                role=str(user.get('role') or 'user'),
                is_active=bool(user.get('is_active', True)),
                created_at=user.get('created_at'),
                last_login_at=user.get('last_login_at'),
                document_count=len(documents),
                active_document_count=len([item for item in documents if item.get('status') != 'archived']),
                draft_count=repo.get_draft_count(),
                generated_output_count=len(repo.list_generated_outputs()),
                approval_count=len(repo.list_approval_log()),
                feedback_count=repo.get_feedback_count(),
            )
        )
    results.sort(key=lambda item: (0 if item.role in {'owner', 'admin'} else 1, item.display_name or item.username or item.user_id))
    return results


@router.post('/pinecone/sync', response_model=PineconeSyncResponse)
def sync_pinecone(
    _admin: AuthContext = Depends(get_admin_auth_context),
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> PineconeSyncResponse:
    try:
        return orchestrator.sync_pinecone()
    except PineconeIntegrationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get('/observability/summary', response_model=ObservabilitySummaryResponse)
def observability_summary(
    _admin: AuthContext = Depends(get_admin_auth_context),
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> ObservabilitySummaryResponse:
    return orchestrator.get_observability_summary()


@router.get('/generated-outputs', response_model=list[GeneratedOutputRecord])
def generated_outputs(
    request_type: str | None = None,
    _admin: AuthContext = Depends(get_admin_auth_context),
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> list[GeneratedOutputRecord]:
    return orchestrator.list_generated_outputs(request_type=request_type)


@router.get('/approval-log', response_model=list[ApprovalLogRecord])
def approval_log(
    _admin: AuthContext = Depends(get_admin_auth_context),
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> list[ApprovalLogRecord]:
    return orchestrator.list_approval_log()


@router.get('/job-descriptions', response_model=list[JobDescriptionRecord])
def job_descriptions(
    _admin: AuthContext = Depends(get_admin_auth_context),
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> list[JobDescriptionRecord]:
    return orchestrator.list_job_descriptions()


@router.get('/conversation-memory', response_model=list[ConversationMemoryRecord])
def conversation_memory(
    _admin: AuthContext = Depends(get_admin_auth_context),
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> list[ConversationMemoryRecord]:
    return orchestrator.list_conversation_memory()


@router.get('/document-ingestion', response_model=list[DocumentIngestionRecord])
def document_ingestion(
    _admin: AuthContext = Depends(get_admin_auth_context),
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> list[DocumentIngestionRecord]:
    return orchestrator.list_document_ingestion()


@router.get('/audit-log', response_model=list[AuditLogRecord])
def audit_log(
    _admin: AuthContext = Depends(get_admin_auth_context),
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> list[AuditLogRecord]:
    return orchestrator.list_audit_events()
