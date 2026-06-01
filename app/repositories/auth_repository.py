from __future__ import annotations

import hashlib
import hmac
import json
import secrets
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

from app.core.config import get_settings

BASE_DIR = Path(__file__).resolve().parents[2]
AUTH_DIR = BASE_DIR / 'data' / 'runtime' / 'auth'
USERS_PATH = AUTH_DIR / 'users.json'
SESSIONS_PATH = AUTH_DIR / 'sessions.json'


class AuthRepository:
    def __init__(self) -> None:
        self._users = self._load_json(USERS_PATH, default=[])
        self._sessions = self._load_json(SESSIONS_PATH, default=[])
        self.sync_owner_roles(write_back=True)
        self._prune_expired_sessions(write_back=True)

    @staticmethod
    def _load_json(path: Path, default: Any) -> Any:
        if not path.exists():
            return deepcopy(default)
        with path.open('r', encoding='utf-8') as handle:
            return json.load(handle)

    @staticmethod
    def _write_json(path: Path, payload: Any) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('w', encoding='utf-8') as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)

    @staticmethod
    def _utc_now() -> datetime:
        return datetime.now(UTC)

    @staticmethod
    def _utc_now_iso() -> str:
        return AuthRepository._utc_now().isoformat()

    @staticmethod
    def _slugify(value: str) -> str:
        slug = ''.join(ch.lower() if ch.isalnum() else '-' for ch in value).strip('-')
        slug = '-'.join(part for part in slug.split('-') if part)
        return slug or f'user-{uuid4().hex[:8]}'

    @staticmethod
    def _hash_password(password: str, salt: str | None = None, iterations: int = 260_000) -> str:
        salt = salt or secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), iterations)
        return f'{iterations}${salt}${digest.hex()}'

    @staticmethod
    def _verify_password(password: str, stored: str) -> bool:
        try:
            iterations_text, salt, expected = stored.split('$', 2)
            iterations = int(iterations_text)
        except ValueError:
            return False
        candidate = AuthRepository._hash_password(password, salt=salt, iterations=iterations)
        return hmac.compare_digest(candidate, stored)

    @staticmethod
    def _hash_token(token: str) -> str:
        return hashlib.sha256(token.encode('utf-8')).hexdigest()

    @staticmethod
    def _clean_user(user: dict[str, Any]) -> dict[str, Any]:
        clean = deepcopy(user)
        clean.pop('password_hash', None)
        return clean

    def _is_configured_owner(self, username: str, email: str) -> bool:
        settings = get_settings()
        if not settings.owner_identifiers_configured():
            return False
        return username.strip().lower() in settings.owner_usernames() or email.strip().lower() in settings.owner_emails()

    def sync_owner_roles(self, write_back: bool = False) -> bool:
        settings = get_settings()
        changed = False
        if settings.owner_identifiers_configured():
            now = self._utc_now_iso()
            owner_found = False
            for user in self._users:
                is_owner = self._is_configured_owner(str(user.get('username', '')), str(user.get('email', '')))
                desired_role = 'owner' if is_owner and not owner_found else 'user'
                if is_owner and not owner_found:
                    owner_found = True
                if user.get('role') != desired_role:
                    user['role'] = desired_role
                    user['updated_at'] = now
                    changed = True
        elif self._users:
            now = self._utc_now_iso()
            owner_found = False
            for user in self._users:
                desired_role = 'owner' if not owner_found else ('user' if user.get('role') in settings.admin_roles() else user.get('role', 'user'))
                if desired_role == 'owner':
                    owner_found = True
                if user.get('role') != desired_role:
                    user['role'] = desired_role
                    user['updated_at'] = now
                    changed = True
        if changed and write_back:
            self._write_json(USERS_PATH, self._users)
        return changed

    def _prune_expired_sessions(self, write_back: bool = False) -> None:
        now = self._utc_now()
        updated = []
        changed = False
        for item in self._sessions:
            expires_at = item.get('expires_at')
            if expires_at:
                try:
                    expires_dt = datetime.fromisoformat(expires_at)
                except ValueError:
                    changed = True
                    continue
                if expires_dt < now:
                    changed = True
                    continue
            updated.append(item)
        self._sessions = updated
        if changed and write_back:
            self._write_json(SESSIONS_PATH, self._sessions)

    def list_users(self) -> list[dict[str, Any]]:
        return [self._clean_user(user) for user in self._users]

    def get_user_by_id(self, user_id: str) -> dict[str, Any] | None:
        for user in self._users:
            if user.get('user_id') == user_id:
                return self._clean_user(user)
        return None

    def get_user_by_username(self, username: str) -> dict[str, Any] | None:
        lookup = username.strip().lower()
        for user in self._users:
            if str(user.get('username', '')).lower() == lookup:
                return self._clean_user(user)
        return None

    def get_user_by_email(self, email: str) -> dict[str, Any] | None:
        lookup = email.strip().lower()
        for user in self._users:
            if str(user.get('email', '')).lower() == lookup:
                return self._clean_user(user)
        return None

    def create_user(self, *, username: str, email: str, password: str, display_name: str | None = None) -> dict[str, Any]:
        settings = get_settings()
        normalized_username = username.strip()
        normalized_email = email.strip().lower()
        if self.get_user_by_username(normalized_username):
            raise ValueError('Username is already in use.')
        if self.get_user_by_email(normalized_email):
            raise ValueError('Email is already in use.')

        user_id = self._slugify(normalized_username)
        is_owner = self._is_configured_owner(normalized_username, normalized_email)
        if not settings.owner_identifiers_configured() and not self._users:
            is_owner = True
        role = 'owner' if is_owner else 'user'
        now = self._utc_now_iso()
        if role == 'owner':
            for existing in self._users:
                if str(existing.get('role') or 'user') in settings.admin_roles():
                    existing['role'] = 'user'
                    existing['updated_at'] = now
        user = {
            'user_id': user_id,
            'username': normalized_username,
            'email': normalized_email,
            'display_name': (display_name or normalized_username).strip(),
            'role': role,
            'password_hash': self._hash_password(password),
            'is_active': True,
            'created_at': now,
            'updated_at': now,
            'last_login_at': None,
        }
        self._users.append(user)
        self.sync_owner_roles(write_back=False)
        self._write_json(USERS_PATH, self._users)
        return self._clean_user(user)

    def authenticate_user(self, identifier: str, password: str) -> dict[str, Any] | None:
        candidate = self.get_user_by_username(identifier) or self.get_user_by_email(identifier)
        if not candidate or not candidate.get('is_active'):
            return None
        stored_user = None
        for item in self._users:
            if item.get('user_id') == candidate['user_id']:
                stored_user = item
                break
        if not stored_user:
            return None
        if not self._verify_password(password, stored_user.get('password_hash', '')):
            return None
        return self._clean_user(stored_user)

    def create_session(self, *, user_id: str, actor: str, role: str, ttl_hours: int) -> dict[str, Any]:
        raw_token = secrets.token_urlsafe(48)
        now = self._utc_now()
        session = {
            'id': f'session_{uuid4().hex[:12]}',
            'token_hash': self._hash_token(raw_token),
            'user_id': user_id,
            'actor': actor,
            'role': role,
            'created_at': now.isoformat(),
            'last_used_at': now.isoformat(),
            'expires_at': (now + timedelta(hours=max(ttl_hours, 1))).isoformat(),
            'revoked_at': None,
        }
        self._sessions.append(session)
        self._write_json(SESSIONS_PATH, self._sessions)
        for item in self._users:
            if item.get('user_id') == user_id:
                item['last_login_at'] = now.isoformat()
                item['updated_at'] = now.isoformat()
                break
        self._write_json(USERS_PATH, self._users)
        clean = deepcopy(session)
        clean.pop('token_hash', None)
        clean['token'] = raw_token
        return clean

    def get_session(self, raw_token: str) -> dict[str, Any] | None:
        self._prune_expired_sessions(write_back=False)
        token_hash = self._hash_token(raw_token)
        now = self._utc_now()
        matched = None
        for item in self._sessions:
            if item.get('token_hash') == token_hash and not item.get('revoked_at'):
                expires_at = item.get('expires_at')
                if expires_at and datetime.fromisoformat(expires_at) < now:
                    continue
                item['last_used_at'] = now.isoformat()
                matched = item
                break
        if matched:
            self._write_json(SESSIONS_PATH, self._sessions)
            clean = deepcopy(matched)
            clean.pop('token_hash', None)
            return clean
        return None

    def revoke_session(self, raw_token: str) -> bool:
        token_hash = self._hash_token(raw_token)
        revoked = False
        now = self._utc_now_iso()
        for item in self._sessions:
            if item.get('token_hash') == token_hash and not item.get('revoked_at'):
                item['revoked_at'] = now
                revoked = True
        if revoked:
            self._write_json(SESSIONS_PATH, self._sessions)
        return revoked


_repo: AuthRepository | None = None


def get_auth_repository() -> AuthRepository:
    global _repo
    if _repo is None:
        _repo = AuthRepository()
    return _repo
