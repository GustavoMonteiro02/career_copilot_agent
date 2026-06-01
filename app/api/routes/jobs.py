from fastapi import APIRouter, Depends

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.api.deps import get_orchestrator
from app.models.job_fit import JobFitRequest, JobFitResponse

router = APIRouter(prefix='/job-fit', tags=['job-fit'])


@router.post('/analyze', response_model=JobFitResponse)
def analyze_job_fit(
    request: JobFitRequest,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> JobFitResponse:
    return orchestrator.analyze_job_fit(request)
