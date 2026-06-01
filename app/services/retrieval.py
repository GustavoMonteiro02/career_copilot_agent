from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any

from app.core.config import Settings
from app.repositories.profile_repository import ProfileRepository


STOPWORDS = {
    'the', 'and', 'for', 'with', 'that', 'this', 'into', 'from', 'your', 'have', 'will',
    'are', 'you', 'our', 'their', 'they', 'about', 'role', 'job', 'work', 'using', 'use'
}

PINECONE_API_VERSION = '2025-10'
DOCUMENT_TYPE_HINTS = {
    'job_description': ['job description', 'vacancy', 'responsibilities', 'requirements'],
    'recruiter_thread': ['recruiter', 'recruitment', 'hiring manager', 'talent acquisition'],
    'cv': ['curriculum', 'resume', 'cv', 'experience'],
    'project_notes': ['project', 'implementation', 'architecture', 'deliverable'],
    'study_note': ['study', 'exam', 'learning', 'theory'],
}


def infer_role_family(text: str = '', tags: list[str] | None = None, document_type: str | None = None) -> str:
    haystack = f"{text} {' '.join(tags or [])} {document_type or ''}".lower()
    if any(token in haystack for token in ['uipath', 'automation', 'rpa', 'agentic ai', 'vb.net']):
        return 'rpa'
    if any(token in haystack for token in ['ai', 'ml', 'machine learning', 'langchain', 'vector', 'pytorch', 'scikit']):
        return 'ai'
    if any(token in haystack for token in ['java', 'spring', 'docker', 'kubernetes', 'backend', 'microservice', 'sql']):
        return 'backend'
    if any(token in haystack for token in ['react', 'frontend', 'mobile', 'react native', 'html', 'css', 'graphql']):
        return 'fullstack'
    if document_type == 'study_note':
        return 'study'
    return 'general'


def infer_chunk_type(label: str = '', text: str = '', document_type: str | None = None, tags: list[str] | None = None) -> str:
    combined = f"{label} {text} {' '.join(tags or [])} {document_type or ''}".lower()
    if 'experience' in combined or 'team lead' in combined or 'developer' in combined or 'engineer' in combined:
        return 'experience'
    if 'project' in combined:
        return 'project'
    if 'summary' in combined or 'about' in combined or document_type == 'cv':
        return 'profile'
    if 'certif' in combined:
        return 'certification'
    if document_type in {'job_description', 'recruiter_thread', 'study_note'}:
        return document_type
    return 'knowledge'


def infer_audience(document_type: str | None = None) -> str:
    if document_type == 'study_note':
        return 'study'
    if document_type == 'recruiter_thread':
        return 'recruiter'
    return 'career'


@dataclass
class RetrievedChunk:
    id: str
    label: str
    source: str
    text: str
    score: float
    document_id: str | None = None
    source_type: str | None = None
    document_type: str | None = None
    chunk_type: str | None = None
    role_family: str | None = None
    verified: bool | None = None
    language: str | None = None
    tags: list[str] | None = None


class KeywordRetriever:
    def __init__(self, repository: ProfileRepository) -> None:
        self.repository = repository

    def _tokenize(self, text: str) -> list[str]:
        tokens = re.findall(r'[a-zA-Z0-9\.+#-]+', text.lower())
        return [token for token in tokens if token not in STOPWORDS and len(token) > 1]

    def _document_type_bonus(self, query: str, document_type: str | None) -> float:
        if not document_type:
            return 0.0
        lowered = query.lower()
        hints = DOCUMENT_TYPE_HINTS.get(document_type, [])
        return 1.2 if any(hint in lowered for hint in hints) else 0.0

    def search(self, query: str, top_k: int = 5) -> list[RetrievedChunk]:
        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []

        results: list[RetrievedChunk] = []
        lowered_query = query.lower()
        for chunk in self.repository.get_chunks():
            metadata_tokens = ' '.join(chunk.get('tags', []))
            haystack_tokens = self._tokenize(chunk['text'] + ' ' + metadata_tokens + ' ' + (chunk.get('document_type') or '') + ' ' + (chunk.get('chunk_type') or ''))
            if not haystack_tokens:
                continue
            overlap = sum(1 for token in query_tokens if token in haystack_tokens)
            tf = overlap / max(len(haystack_tokens), 1)
            bonus = sum(0.3 for token in query_tokens if token in chunk.get('tags', []))
            bonus += self._document_type_bonus(query, chunk.get('document_type'))
            if chunk.get('verified'):
                bonus += 0.2
            role_family = chunk.get('role_family') or infer_role_family(chunk['text'], chunk.get('tags', []), chunk.get('document_type'))
            if role_family in lowered_query:
                bonus += 0.5
            score = tf * 10 + overlap + bonus
            if score > 0:
                results.append(
                    RetrievedChunk(
                        id=chunk['id'],
                        label=chunk['label'],
                        source=chunk['source'],
                        text=chunk['text'],
                        score=round(score, 3),
                        document_id=chunk.get('document_id'),
                        source_type=chunk.get('source_type'),
                        document_type=chunk.get('document_type'),
                        chunk_type=chunk.get('chunk_type') or infer_chunk_type(chunk.get('label', ''), chunk['text'], chunk.get('document_type'), chunk.get('tags', [])),
                        role_family=role_family,
                        verified=chunk.get('verified', True),
                        language=chunk.get('language', 'en'),
                        tags=chunk.get('tags', []),
                    )
                )
        results.sort(key=lambda item: item.score, reverse=True)
        return results[:top_k]


class PineconeIntegrationError(RuntimeError):
    pass


class PineconeRetriever:
    def __init__(self, repository: ProfileRepository, settings: Settings) -> None:
        self.repository = repository
        self.settings = settings
        self._fallback = KeywordRetriever(repository)

    def enabled(self) -> bool:
        return bool(self.settings.use_pinecone and self.settings.pinecone_api_key)

    def _headers(self) -> dict[str, str]:
        if not self.settings.pinecone_api_key:
            raise PineconeIntegrationError('Pinecone API key is missing.')
        return {
            'Api-Key': self.settings.pinecone_api_key,
            'Content-Type': 'application/json',
            'X-Pinecone-API-Version': PINECONE_API_VERSION,
        }

<<<<<<< HEAD
    def _request_json(self, url: str, payload: Any | None = None, *, method: str = 'POST') -> dict[str, Any]:
=======
    def _request_json(self, url: str, payload: dict[str, Any] | None = None, *, method: str = 'POST') -> dict[str, Any]:
>>>>>>> origin/Custumize-Prompt_pages
        data = json.dumps(payload or {}).encode('utf-8') if method != 'GET' else None
        request = urllib.request.Request(url, data=data, headers=self._headers(), method=method)
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                body = response.read().decode('utf-8')
        except urllib.error.HTTPError as exc:
            raise PineconeIntegrationError(exc.read().decode('utf-8', errors='ignore') or str(exc)) from exc
        except urllib.error.URLError as exc:
            raise PineconeIntegrationError(str(exc)) from exc
        return json.loads(body) if body else {}

<<<<<<< HEAD
    def _request_text_upsert(self, url: str, records: list[dict[str, Any]]) -> dict[str, Any]:
        if not self.settings.pinecone_api_key:
            raise PineconeIntegrationError('Pinecone API key is missing.')
        body = '\n'.join(json.dumps(record, ensure_ascii=False) for record in records).encode('utf-8')
        headers = {
            'Api-Key': self.settings.pinecone_api_key,
            'Content-Type': 'application/x-ndjson',
            'X-Pinecone-API-Version': PINECONE_API_VERSION,
        }
        request = urllib.request.Request(url, data=body, headers=headers, method='POST')
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                raw = response.read().decode('utf-8')
        except urllib.error.HTTPError as exc:
            raise PineconeIntegrationError(exc.read().decode('utf-8', errors='ignore') or str(exc)) from exc
        except urllib.error.URLError as exc:
            raise PineconeIntegrationError(str(exc)) from exc
        return json.loads(raw) if raw else {}

=======
>>>>>>> origin/Custumize-Prompt_pages
    def _control_plane_base(self) -> str:
        return 'https://api.pinecone.io'

    def _data_plane_base(self) -> str:
        if self.settings.pinecone_index_host:
            return f"https://{self.settings.pinecone_index_host}"
        raise PineconeIntegrationError('PINECONE_INDEX_HOST is not configured.')

    def _ensure_index(self) -> None:
        if self.settings.pinecone_index_host:
            return
        if not self.settings.pinecone_create_index_if_missing:
            raise PineconeIntegrationError('PINECONE_INDEX_HOST is not configured and auto creation is disabled.')
        existing = self._request_json(f"{self._control_plane_base()}/indexes/{self.settings.pinecone_index}", method='GET')
        if existing.get('host'):
            self.settings.pinecone_index_host = existing.get('host')
            return

    def _build_record(self, chunk: dict[str, Any]) -> dict[str, Any]:
        text_field = self.settings.pinecone_text_field
        chunk_type = chunk.get('chunk_type') or infer_chunk_type(chunk.get('label', ''), chunk.get('text', ''), chunk.get('document_type'), chunk.get('tags', []))
        role_family = chunk.get('role_family') or infer_role_family(chunk.get('text', ''), chunk.get('tags', []), chunk.get('document_type'))
        record = {
            '_id': chunk['id'],
            text_field: chunk['text'],
            'source': chunk.get('source'),
            'label': chunk.get('label'),
            'document_id': chunk.get('document_id'),
            'source_type': chunk.get('source_type'),
            'document_type': chunk.get('document_type'),
            'chunk_type': chunk_type,
            'role_family': role_family,
            'verified': bool(chunk.get('verified', True)),
            'language': chunk.get('language', 'en'),
            'audience': chunk.get('audience') or infer_audience(chunk.get('document_type')),
            'tags': chunk.get('tags', []),
        }
        return record

    def sync_repository_chunks(self) -> dict[str, Any]:
        if not self.enabled():
            raise PineconeIntegrationError('Pinecone integration is disabled or missing an API key.')
        self._ensure_index()
        records = [self._build_record(chunk) for chunk in self.repository.get_chunks()]
<<<<<<< HEAD
        self._request_text_upsert(
            f"{self._data_plane_base()}/records/namespaces/{urllib.parse.quote(self.settings.pinecone_namespace)}/upsert",
            records,
        )
=======
        payload = {'namespace': self.settings.pinecone_namespace, 'records': records}
        self._request_json(f"{self._data_plane_base()}/records/namespaces/{urllib.parse.quote(self.settings.pinecone_namespace)}/upsert", payload)
>>>>>>> origin/Custumize-Prompt_pages
        return {'index': self.settings.pinecone_index, 'host': self.settings.pinecone_index_host, 'records_upserted': len(records), 'namespace': self.settings.pinecone_namespace}

    def search(self, query: str, top_k: int = 5) -> list[RetrievedChunk]:
        if not self.enabled() or not self.settings.pinecone_index_host:
            return self._fallback.search(query, top_k=top_k)
        payload = {'top_k': top_k, 'namespace': self.settings.pinecone_namespace, 'query': {'inputs': {'text': query}}}
        try:
            response = self._request_json(f"{self._data_plane_base()}/records/namespaces/{urllib.parse.quote(self.settings.pinecone_namespace)}/search", payload)
            matches = response.get('result', {}).get('hits', [])
            if not matches:
                return self._fallback.search(query, top_k=top_k)
            items: list[RetrievedChunk] = []
            for match in matches:
                fields = match.get('fields', {})
                items.append(
                    RetrievedChunk(
                        id=match.get('_id', ''),
                        label=fields.get('label', fields.get('title', 'Retrieved chunk')),
                        source=fields.get('source', 'pinecone'),
                        text=fields.get(self.settings.pinecone_text_field, ''),
                        score=round(float(match.get('_score', 0.0)), 3),
                        document_id=fields.get('document_id'),
                        source_type=fields.get('source_type'),
                        document_type=fields.get('document_type'),
                        chunk_type=fields.get('chunk_type'),
                        role_family=fields.get('role_family'),
                        verified=fields.get('verified'),
                        language=fields.get('language'),
                        tags=fields.get('tags', []),
                    )
                )
            return items
        except PineconeIntegrationError:
            return self._fallback.search(query, top_k=top_k)
