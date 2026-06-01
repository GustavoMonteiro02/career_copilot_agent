from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.core.config import get_settings

router = APIRouter(tags=['health'])


@router.get('/health')
def healthcheck() -> dict[str, str]:
    return {'status': 'ok'}


@router.get('/health/live')
def liveness() -> dict[str, str]:
    return {'status': 'alive'}


@router.get('/health/ready')
def readiness() -> JSONResponse:
    report = get_settings().readiness_report()
    code = status.HTTP_200_OK if report['ready'] else status.HTTP_503_SERVICE_UNAVAILABLE
    return JSONResponse(status_code=code, content=report)
