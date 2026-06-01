from __future__ import annotations

import re

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

from app.api.deps import get_optional_auth_context
from app.core.auth import AuthContext
from app.core.config import get_settings
from app.models.auth import AuthStatusResponse, LoginRequest, LoginResponse, LogoutResponse, SignupRequest, SignupResponse
from app.repositories.auth_repository import get_auth_repository

router = APIRouter(prefix='/auth', tags=['auth'])

EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
USERNAME_RE = re.compile(r'^[A-Za-z0-9._-]{3,50}$')


def _status_from_auth(auth: AuthContext) -> AuthStatusResponse:
    return AuthStatusResponse(
        auth_enabled=get_settings().auth_enabled,
        authenticated=auth.authenticated,
        user_id=auth.user_id,
        actor=auth.actor,
        role=auth.role,
        token_label=auth.token_label,
        username=auth.username,
        email=auth.email,
        display_name=auth.display_name,
    )


@router.get('/me', response_model=AuthStatusResponse)
def auth_me(auth: AuthContext = Depends(get_optional_auth_context)) -> AuthStatusResponse:
    return _status_from_auth(auth)


@router.post('/signup', response_model=SignupResponse, status_code=status.HTTP_201_CREATED)
def signup(payload: SignupRequest) -> SignupResponse:
    settings = get_settings()
    if not settings.users_open_signup:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Sign-up is currently disabled.')
    if not USERNAME_RE.match(payload.username):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Username may only contain letters, numbers, dots, underscores, and hyphens.')
    if not EMAIL_RE.match(payload.email):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Enter a valid email address.')
    if len(payload.password) < 8:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Password must be at least 8 characters long.')

    repo = get_auth_repository()
    try:
        user = repo.create_user(username=payload.username, email=payload.email, password=payload.password, display_name=payload.display_name)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc

    return SignupResponse(created=True, requires_login=True, **user)


@router.post('/login', response_model=LoginResponse)
def login(payload: LoginRequest, response: Response) -> LoginResponse:
    settings = get_settings()
    repo = get_auth_repository()
    user = repo.authenticate_user(payload.identifier, payload.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid username/email or password.')
    session = repo.create_session(
        user_id=str(user['user_id']),
        actor=str(user.get('display_name') or user.get('username') or user['user_id']),
        role=str(user.get('role') or 'user'),
        ttl_hours=settings.session_ttl_hours,
    )
    response.set_cookie(
        key=settings.session_cookie_name,
        value=session['token'],
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite.lower(),
        max_age=settings.session_ttl_hours * 3600,
        domain=settings.cookie_domain,
        path='/',
    )
    return LoginResponse(
        authenticated=True,
        user_id=str(user['user_id']),
        actor=str(user.get('display_name') or user.get('username') or user['user_id']),
        role=str(user.get('role') or 'user'),
        token_label='session',
        username=user.get('username'),
        email=user.get('email'),
        display_name=user.get('display_name'),
    )


@router.post('/logout', response_model=LogoutResponse)
def logout(request: Request, response: Response, auth: AuthContext = Depends(get_optional_auth_context)) -> LogoutResponse:
    settings = get_settings()
    token = request.cookies.get(settings.session_cookie_name)
    if token:
        get_auth_repository().revoke_session(token)
    response.delete_cookie(key=settings.session_cookie_name, domain=settings.cookie_domain, path='/')
    return LogoutResponse(logged_out=True)
