from fastapi import APIRouter, Depends

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.api.deps import get_orchestrator
from app.models.study import StudyRequest, StudyResponse

router = APIRouter(prefix='/study', tags=['study'])


@router.post('/explain', response_model=StudyResponse)
def explain_topic(
    request: StudyRequest,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> StudyResponse:
    return orchestrator.explain_topic(request)
