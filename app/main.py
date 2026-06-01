from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.api.routes.admin import router as admin_router
from app.api.routes.auth import router as auth_router
from app.api.routes.drafts import router as drafts_router
from app.api.routes.feedback import router as feedback_router
from app.api.routes.health import router as health_router
from app.api.routes.ingestion import router as ingestion_router
from app.api.routes.jobs import router as jobs_router
from app.api.routes.presets import router as presets_router
from app.api.routes.profile import router as profile_router
from app.api.routes.study import router as study_router
from app.api.routes.workspace import router as workspace_router
from app.api.routes.writing import router as writing_router
from app.core.auth import resolve_auth_context
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.core.observability import ObservabilityService
from app.core.runtime_context import get_runtime_context, set_runtime_context
from app.repositories.profile_repository import get_profile_repository

configure_logging()
logger = logging.getLogger(__name__)
settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    report = settings.readiness_report()
    for warning in report['warnings']:
        logger.warning(warning)
    if settings.app_env.lower() == 'production' and not report['ready']:
        raise RuntimeError('Startup configuration is not production-ready: ' + '; '.join(report['issues']))
    app.state.readiness_report = report
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins(),
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS'],
    allow_headers=['Authorization', 'Content-Type', 'X-User-Id', 'X-Actor', 'X-User-Role'],
    expose_headers=['x-trace-id', 'x-request-id', 'x-user-id'],
)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.allowed_hosts())

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(workspace_router)
app.include_router(jobs_router)
app.include_router(writing_router)
app.include_router(study_router)
app.include_router(admin_router)
app.include_router(ingestion_router)
app.include_router(drafts_router)
app.include_router(presets_router)
app.include_router(feedback_router)

STATIC_DIR = Path(__file__).resolve().parent / 'static'
if STATIC_DIR.exists():
    app.mount('/static', StaticFiles(directory=STATIC_DIR), name='static')



@app.middleware('http')
async def request_context_middleware(request: Request, call_next):
    trace_id = f'trace_{uuid4().hex[:10]}'
    request_id = f'req_{uuid4().hex[:10]}'
    set_runtime_context(trace_id=trace_id, request_id=request_id)
    start = perf_counter()

    auth_context = None
    path = request.url.path
    is_exempt = request.method == 'OPTIONS' or path == '/' or path.startswith('/static') or path.startswith('/app') or path.startswith('/health') or path in {'/auth/signup', '/auth/login', '/auth/me'}

    if not is_exempt:
        try:
            auth_context = resolve_auth_context(request, settings)
            request.state.auth_context = auth_context
            set_runtime_context(user_id=auth_context.user_id, actor=auth_context.actor, role=auth_context.role)
        except Exception as exc:
            duration_ms = (perf_counter() - start) * 1000
            default_repo = get_profile_repository(settings.default_user_id)
            ObservabilityService(default_repo).record_request(
                path=path,
                method=request.method,
                status_code=401,
                duration_ms=duration_ms,
                runtime=get_runtime_context(),
            )
            response = JSONResponse(
                status_code=getattr(exc, 'status_code', 401),
                content={'detail': getattr(exc, 'detail', str(exc))},
                headers={'x-trace-id': trace_id, 'x-request-id': request_id},
            )
            return _apply_security_headers(response)

    try:
        response = await call_next(request)
    except Exception:
        duration_ms = (perf_counter() - start) * 1000
        runtime = get_runtime_context()
        repo = get_profile_repository(runtime.user_id or settings.default_user_id)
        ObservabilityService(repo).record_request(path=path, method=request.method, status_code=500, duration_ms=duration_ms, runtime=runtime)
        response = JSONResponse(status_code=500, content={'detail': 'Internal server error.'}, headers={'x-trace-id': trace_id, 'x-request-id': request_id})
        return _apply_security_headers(response)

    duration_ms = (perf_counter() - start) * 1000
    runtime = get_runtime_context()
    repo = get_profile_repository(runtime.user_id or settings.default_user_id)
    ObservabilityService(repo).record_request(path=path, method=request.method, status_code=response.status_code, duration_ms=duration_ms, runtime=runtime)
    response.headers['x-trace-id'] = trace_id
    response.headers['x-request-id'] = request_id
    if runtime.user_id:
        response.headers['x-user-id'] = runtime.user_id
    return _apply_security_headers(response)


def _apply_security_headers(response):
    if not settings.secure_headers_enabled:
        return response
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    response.headers['Permissions-Policy'] = 'camera=(), microphone=(), geolocation=()'
    response.headers['Cross-Origin-Opener-Policy'] = 'same-origin'
    response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self' http: https:; font-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    return response


@app.get('/', include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url='/app')


@app.get('/app', include_in_schema=False)
def frontend() -> FileResponse:
    return FileResponse(STATIC_DIR / 'index.html')
