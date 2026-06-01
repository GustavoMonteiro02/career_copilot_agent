from fastapi import APIRouter, Depends, HTTPException

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.api.deps import get_orchestrator
from app.models.drafts import DraftDecisionRequest, DraftListResponse, DraftRecord

router = APIRouter(prefix='/drafts', tags=['drafts'])


@router.get('', response_model=DraftListResponse)
def list_drafts(
    status: str | None = None,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> DraftListResponse:
    return orchestrator.list_drafts(status=status)


@router.post('/{draft_id}/approve', response_model=DraftRecord)
def approve_draft(
    draft_id: str,
    request: DraftDecisionRequest,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> DraftRecord:
    try:
        return orchestrator.approve_draft(draft_id, notes=request.notes)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail='Draft not found.') from exc


@router.post('/{draft_id}/reject', response_model=DraftRecord)
def reject_draft(
    draft_id: str,
    request: DraftDecisionRequest,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> DraftRecord:
    try:
        return orchestrator.reject_draft(draft_id, notes=request.notes)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail='Draft not found.') from exc
