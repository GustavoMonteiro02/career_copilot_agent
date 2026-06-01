from fastapi import APIRouter, Depends

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.api.deps import get_orchestrator
from app.models.admin import ProviderStatusResponse

router = APIRouter(prefix='/workspace', tags=['workspace'])


@router.get('/status', response_model=ProviderStatusResponse)
def workspace_status(
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> ProviderStatusResponse:
    return orchestrator.get_provider_status()
