from fastapi import APIRouter, Depends

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.api.deps import get_orchestrator
from app.models.presets import PresetCreateRequest, PresetListResponse, PresetRecord

router = APIRouter(prefix='/presets', tags=['presets'])


@router.get('', response_model=PresetListResponse)
def list_presets(
    kind: str | None = None,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> PresetListResponse:
    return orchestrator.list_presets(kind=kind)


@router.post('', response_model=PresetRecord)
def create_preset(
    request: PresetCreateRequest,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> PresetRecord:
    return orchestrator.create_preset(request)
