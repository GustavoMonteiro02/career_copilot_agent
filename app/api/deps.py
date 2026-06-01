from __future__ import annotations

from fastapi import HTTPException, Request, status

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.core.auth import AuthContext, resolve_auth_context
from app.core.config import get_settings
from app.core.runtime_context import set_runtime_context
from app.repositories.profile_repository import get_profile_repository


def get_auth_context(request: Request) -> AuthContext:
    settings = get_settings()
    auth = resolve_auth_context(request, settings)
    set_runtime_context(user_id=auth.user_id, actor=auth.actor, role=auth.role)
    request.state.auth_context = auth
    return auth




def get_optional_auth_context(request: Request) -> AuthContext:
    settings = get_settings()
    auth = resolve_auth_context(request, settings, required=False)
    if auth.authenticated:
        set_runtime_context(user_id=auth.user_id, actor=auth.actor, role=auth.role)
    request.state.auth_context = auth
    return auth

def get_admin_auth_context(request: Request) -> AuthContext:
    settings = get_settings()
    auth = getattr(request.state, 'auth_context', None) or get_auth_context(request)
    if auth.role not in settings.admin_roles():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Admin role required.')
    return auth


def get_orchestrator(request: Request) -> CareerCopilotOrchestrator:
    settings = get_settings()
    auth = getattr(request.state, 'auth_context', None) or get_auth_context(request)
    repository = get_profile_repository(auth.user_id)
    return CareerCopilotOrchestrator(repository, settings=settings, auth_context=auth)
