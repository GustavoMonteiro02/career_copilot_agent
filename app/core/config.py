from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    app_name: str = Field(default='Career Copilot Agent', alias='APP_NAME')
    app_env: str = Field(default='development', alias='APP_ENV')

    auth_enabled: bool = Field(default=True, alias='AUTH_ENABLED')
    api_token: str | None = Field(default=None, alias='API_TOKEN')
    api_tokens_json: str | None = Field(default=None, alias='API_TOKENS_JSON')
    default_user_id: str = Field(default='gustavo', alias='DEFAULT_USER_ID')
    default_actor_name: str = Field(default='local-user', alias='DEFAULT_ACTOR_NAME')
    admin_roles_csv: str = Field(default='owner,admin', alias='ADMIN_ROLES')
    users_open_signup: bool = Field(default=True, alias='USERS_OPEN_SIGNUP')
    session_cookie_name: str = Field(default='career_copilot_session', alias='SESSION_COOKIE_NAME')
    session_ttl_hours: int = Field(default=168, alias='SESSION_TTL_HOURS')
    cookie_secure: bool = Field(default=False, alias='COOKIE_SECURE')
    cookie_samesite: str = Field(default='lax', alias='COOKIE_SAMESITE')
    cookie_domain: str | None = Field(default=None, alias='COOKIE_DOMAIN')
    owner_emails_csv: str = Field(default='', alias='OWNER_EMAILS')
    owner_usernames_csv: str = Field(default='', alias='OWNER_USERNAMES')

    allowed_origins_csv: str = Field(default='http://127.0.0.1:8000,http://localhost:8000', alias='ALLOWED_ORIGINS')
    allowed_hosts_csv: str = Field(default='127.0.0.1,localhost,testserver', alias='ALLOWED_HOSTS')
    cors_allow_credentials: bool = Field(default=True, alias='CORS_ALLOW_CREDENTIALS')
    secure_headers_enabled: bool = Field(default=True, alias='SECURE_HEADERS_ENABLED')
    max_upload_size_mb: int = Field(default=10, alias='MAX_UPLOAD_SIZE_MB')

    use_llm: bool = Field(default=False, alias='USE_LLM')
    llm_provider: str = Field(default='gemini', alias='LLM_PROVIDER')
    llm_model: str = Field(default='gemini-2.5-flash', alias='LLM_MODEL')
    llm_temperature: float = Field(default=0.2, alias='LLM_TEMPERATURE')

    gemini_api_key: str | None = Field(default=None, alias='GEMINI_API_KEY')
    groq_api_key: str | None = Field(default=None, alias='GROQ_API_KEY')
    openai_api_key: str | None = Field(default=None, alias='OPENAI_API_KEY')

    use_pinecone: bool = Field(default=False, alias='USE_PINECONE')
    pinecone_api_key: str | None = Field(default=None, alias='PINECONE_API_KEY')
    pinecone_index: str = Field(default='career-copilot', alias='PINECONE_INDEX')
    pinecone_index_host: str | None = Field(default=None, alias='PINECONE_INDEX_HOST')
    pinecone_namespace: str = Field(default='career-profile', alias='PINECONE_NAMESPACE')
    pinecone_cloud: str = Field(default='aws', alias='PINECONE_CLOUD')
    pinecone_region: str = Field(default='us-east-1', alias='PINECONE_REGION')
    pinecone_create_index_if_missing: bool = Field(default=True, alias='PINECONE_CREATE_INDEX_IF_MISSING')
    pinecone_embed_model: str = Field(default='llama-text-embed-v2', alias='PINECONE_EMBED_MODEL')
    pinecone_text_field: str = Field(default='chunk_text', alias='PINECONE_TEXT_FIELD')

    log_json: bool = Field(default=False, alias='LOG_JSON')

    def token_map(self) -> dict[str, dict[str, Any]]:
        mapping: dict[str, dict[str, Any]] = {}
        if self.api_token:
            mapping[self.api_token] = {
                'user_id': self.default_user_id,
                'role': 'owner',
                'actor': self.default_actor_name,
                'label': 'default-token',
            }
        if not self.api_tokens_json:
            return mapping
        try:
            raw = json.loads(self.api_tokens_json)
        except json.JSONDecodeError:
            return mapping
        if isinstance(raw, dict):
            for token, payload in raw.items():
                if not token:
                    continue
                if isinstance(payload, str):
                    mapping[token] = {
                        'user_id': payload,
                        'role': 'user',
                        'actor': payload,
                        'label': 'json-token',
                    }
                elif isinstance(payload, dict):
                    mapping[token] = {
                        'user_id': str(payload.get('user_id') or self.default_user_id),
                        'role': str(payload.get('role') or 'user'),
                        'actor': str(payload.get('actor') or payload.get('user_id') or self.default_actor_name),
                        'label': str(payload.get('label') or 'json-token'),
                    }
        return mapping

    def admin_roles(self) -> set[str]:
        return {item.strip() for item in self.admin_roles_csv.split(',') if item.strip()} or {'owner', 'admin'}

    def owner_emails(self) -> set[str]:
        return {item.strip().lower() for item in self.owner_emails_csv.split(',') if item.strip()}

    def owner_usernames(self) -> set[str]:
        return {item.strip().lower() for item in self.owner_usernames_csv.split(',') if item.strip()}

    def owner_identifiers_configured(self) -> bool:
        return bool(self.owner_emails() or self.owner_usernames())

    def allowed_origins(self) -> list[str]:
        return [item.strip() for item in self.allowed_origins_csv.split(',') if item.strip()]

    def allowed_hosts(self) -> list[str]:
        hosts = [item.strip() for item in self.allowed_hosts_csv.split(',') if item.strip()]
        return hosts or ['127.0.0.1', 'localhost']

    def public_admin_settings(self) -> dict[str, Any]:
        return {
            'app_name': self.app_name,
            'app_env': self.app_env,
            'auth_enabled': self.auth_enabled,
            'users_open_signup': self.users_open_signup,
            'session_ttl_hours': self.session_ttl_hours,
            'session_cookie_name': self.session_cookie_name,
            'admin_roles': sorted(self.admin_roles()),
            'owner_emails': sorted(self.owner_emails()),
            'owner_usernames': sorted(self.owner_usernames()),
            'use_llm': self.use_llm,
            'llm_provider': self.llm_provider,
            'llm_model': self.llm_model,
            'use_pinecone': self.use_pinecone,
            'pinecone_index': self.pinecone_index,
            'pinecone_namespace': self.pinecone_namespace,
            'allowed_origins': self.allowed_origins(),
            'allowed_hosts': self.allowed_hosts(),
            'max_upload_size_mb': self.max_upload_size_mb,
        }

    def readiness_report(self) -> dict[str, Any]:
        issues: list[str] = []
        warnings: list[str] = []
        services = {
            'auth': {'enabled': self.auth_enabled, 'configured': True, 'open_signup': self.users_open_signup, 'session_cookie_name': self.session_cookie_name},
            'llm': {'enabled': self.use_llm, 'configured': True},
            'pinecone': {'enabled': self.use_pinecone, 'configured': True},
            'cors': {'configured_origins': self.allowed_origins()},
            'uploads': {'max_upload_size_mb': self.max_upload_size_mb},
        }

        token_map = self.token_map()
        if self.auth_enabled and not self.users_open_signup and not token_map:
            warnings.append('Sign-up is disabled and no service API token is configured. Create a user account before exposing the app.')
        if self.auth_enabled and any(token.startswith('change-me-') or token == 'change-me-career-copilot-token' for token in token_map):
            if self.app_env.lower() == 'production':
                issues.append('Default placeholder API token is still configured in production.')
            else:
                warnings.append('Default placeholder API token is configured. Replace it before exposing the app if you intend to use service tokens.')
        if self.session_ttl_hours <= 0:
            issues.append('SESSION_TTL_HOURS must be greater than zero.')
        if self.cookie_samesite.lower() not in {'lax', 'strict', 'none'}:
            issues.append('COOKIE_SAMESITE must be one of lax, strict, or none.')
        if self.cookie_samesite.lower() == 'none' and not self.cookie_secure:
            warnings.append('Cookies with SameSite=None should also set COOKIE_SECURE=true for browser compatibility.')
        if self.app_env.lower() == 'production' and '*' in self.allowed_origins():
            issues.append('Wildcard CORS origin is not allowed in production.')
        if self.use_llm:
            configured = bool(self.gemini_api_key or self.groq_api_key or self.openai_api_key)
            services['llm']['configured'] = configured
            if not configured:
                warnings.append('LLM usage is enabled but no provider key is configured. The app will fall back to local logic where possible.')
        if self.use_pinecone:
            configured = bool(self.pinecone_api_key and self.pinecone_index)
            services['pinecone']['configured'] = configured
            if not configured:
                warnings.append('Pinecone usage is enabled but the Pinecone configuration is incomplete.')
        if self.max_upload_size_mb <= 0:
            issues.append('MAX_UPLOAD_SIZE_MB must be greater than zero.')
        if self.auth_enabled and self.owner_identifiers_configured() is False:
            warnings.append('No OWNER_EMAILS or OWNER_USERNAMES configured. The first signed-up user will become owner.')
        return {'ready': not issues, 'issues': issues, 'warnings': warnings, 'services': services}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
