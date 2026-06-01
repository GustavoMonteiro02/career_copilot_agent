from __future__ import annotations

from dataclasses import dataclass

from fastapi import HTTPException, Request, status

from app.core.config import Settings
from app.repositories.auth_repository import get_auth_repository


@dataclass(slots=True)
class AuthContext:
    user_id: str | None
    actor: str | None
    role: str | None
    authenticated: bool
    token_label: str | None = None
    username: str | None = None
    email: str | None = None
    display_name: str | None = None


ANONYMOUS_CONTEXT = AuthContext(
    user_id=None,
    actor=None,
    role=None,
    authenticated=False,
    token_label=None,
)


def _header_token(request: Request) -> str | None:
    auth = request.headers.get('authorization', '').strip()
    if not auth:
        return None
    if auth.lower().startswith('bearer '):
        return auth[7:].strip() or None
    return None


def _cookie_token(request: Request, settings: Settings) -> str | None:
    token = request.cookies.get(settings.session_cookie_name)
    return token.strip() if token else None


def _build_session_context(session: dict, settings: Settings) -> AuthContext:
    repo = get_auth_repository()
    user = repo.get_user_by_id(str(session.get('user_id') or settings.default_user_id))
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Session user no longer exists.')
    return AuthContext(
        user_id=str(user.get('user_id') or settings.default_user_id),
        actor=str(user.get('display_name') or user.get('username') or user.get('user_id') or settings.default_actor_name),
        role=str(user.get('role') or session.get('role') or 'user'),
        authenticated=True,
        token_label='session',
        username=user.get('username'),
        email=user.get('email'),
        display_name=user.get('display_name'),
    )


def resolve_auth_context(request: Request, settings: Settings, *, required: bool = True) -> AuthContext:
    header_user = (request.headers.get('x-user-id') or '').strip()
    if not settings.auth_enabled:
        user_id = header_user or settings.default_user_id
        actor = request.headers.get('x-actor') or user_id or settings.default_actor_name
        role = request.headers.get('x-user-role') or 'owner'
        return AuthContext(user_id=user_id, actor=actor, role=role, authenticated=False, token_label='auth-disabled')

    repo = get_auth_repository()

    cookie_token = _cookie_token(request, settings)
    if cookie_token:
        session = repo.get_session(cookie_token)
        if session:
            context = _build_session_context(session, settings)
            if header_user and header_user != context.user_id and context.role not in settings.admin_roles():
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Session is not allowed to impersonate another user.')
            return context

    header_token = _header_token(request)
    if header_token:
        session = repo.get_session(header_token)
        if session:
            context = _build_session_context(session, settings)
            if header_user and header_user != context.user_id and context.role not in settings.admin_roles():
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Session is not allowed to impersonate another user.')
            return context

        mapping = settings.token_map()
        identity = mapping.get(header_token)
        if identity:
            user_id = str(identity.get('user_id') or settings.default_user_id)
            if header_user and header_user != user_id and identity.get('role') not in settings.admin_roles():
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Token is not allowed to impersonate another user.')
            if header_user and identity.get('role') in settings.admin_roles():
                user_id = header_user
            actor = str(identity.get('actor') or user_id or settings.default_actor_name)
            role = str(identity.get('role') or 'user')
            token_label = str(identity.get('label') or 'api-token')
            return AuthContext(user_id=user_id, actor=actor, role=role, authenticated=True, token_label=token_label)

    if required:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Authentication required. Sign up first, then log in.')
    return ANONYMOUS_CONTEXT
