from fastapi import APIRouter, Depends

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.api.deps import get_orchestrator
from app.models.feedback import FeedbackRequest, FeedbackResponse

router = APIRouter(prefix='/feedback', tags=['feedback'])


@router.post('', response_model=FeedbackResponse)
def create_feedback(
    request: FeedbackRequest,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> FeedbackResponse:
    return orchestrator.record_feedback(request)
