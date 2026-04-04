from fastapi import APIRouter, Depends

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.api.deps import get_orchestrator
from app.models.writing import (
    CoverLetterRequest,
    CoverLetterResponse,
    RecruiterReplyRequest,
    RecruiterReplyResponse,
)

router = APIRouter(prefix='/writing', tags=['writing'])


@router.post('/recruiter-reply', response_model=RecruiterReplyResponse)
def recruiter_reply(
    request: RecruiterReplyRequest,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> RecruiterReplyResponse:
    return orchestrator.generate_recruiter_reply(request)


@router.post('/cover-letter', response_model=CoverLetterResponse)
def cover_letter(
    request: CoverLetterRequest,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> CoverLetterResponse:
    return orchestrator.generate_cover_letter(request)
