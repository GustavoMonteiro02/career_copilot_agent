from fastapi import APIRouter, Depends

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.api.deps import get_orchestrator
from app.models.profile import ProfileCustomizationRequest, ProfileResponse

router = APIRouter(prefix='/profile', tags=['profile'])


@router.get('', response_model=ProfileResponse)
def profile(
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> ProfileResponse:
    return orchestrator.get_profile()


@router.put('/customization', response_model=ProfileResponse)
def update_profile_customization(
    request: ProfileCustomizationRequest,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> ProfileResponse:
    return orchestrator.update_profile_customization(request)
