from __future__ import annotations

import json
from copy import deepcopy
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any
from uuid import uuid4

from app.core.config import get_settings


BASE_DIR = Path(__file__).resolve().parents[2]
SEED_DIR = BASE_DIR / 'data' / 'seed'
RUNTIME_BASE_DIR = BASE_DIR / 'data' / 'runtime'
USERS_DIR = RUNTIME_BASE_DIR / 'users'


class ProfileRepository:
    def __init__(self, user_id: str = 'gustavo') -> None:
        self.user_id = self._slugify(user_id)
        self.user_dir = USERS_DIR / self.user_id
        self.overrides_path = self.user_dir / 'profile_overrides.json'
        self.user_chunks_path = self.user_dir / 'user_chunks.json'
        self.drafts_path = self.user_dir / 'drafts.json'
        self.presets_path = self.user_dir / 'presets.json'
        self.feedback_path = self.user_dir / 'feedback.json'
        self.generated_outputs_path = self.user_dir / 'generated_outputs.json'
        self.approval_log_path = self.user_dir / 'approval_log.json'
        self.job_descriptions_path = self.user_dir / 'job_descriptions.json'
        self.conversation_memory_path = self.user_dir / 'conversation_memory.json'
        self.document_ingestion_path = self.user_dir / 'document_ingestion.json'
        self.observability_path = self.user_dir / 'observability.json'
        self.audit_log_path = self.user_dir / 'audit_log.json'

<<<<<<< HEAD
        seed_profile = self._load_json(SEED_DIR / 'profile.json', default=self._default_seed_profile())
        self._base_profile = self._blank_profile_template(seed_profile)
        self._seed_chunks = []
=======
        seed_profile = self._load_json(SEED_DIR / 'profile.json')
        seed_chunks = self._load_json(SEED_DIR / 'source_chunks.json')
        settings = get_settings()
        default_user_slug = self._slugify(settings.default_user_id)
        auth_users = self._load_json(RUNTIME_BASE_DIR / 'auth' / 'users.json', default=[])
        user_record = next((item for item in auth_users if item.get('user_id') == self.user_id), None)
        self.use_seed_data = self.user_id == default_user_slug or str((user_record or {}).get('role') or '') == 'owner'
        self._base_profile = seed_profile if self.use_seed_data else self._blank_profile_template(seed_profile)
        self._seed_chunks = seed_chunks if self.use_seed_data else []
>>>>>>> origin/Custumize-Prompt_pages
        self._overrides = self._load_json(self.overrides_path, default={})
        self._runtime_chunks = self._load_json(self.user_chunks_path, default=[])
        self._drafts = self._load_json(self.drafts_path, default=[])
        self._presets = self._load_json(self.presets_path, default=self._default_presets())
        self._feedback = self._load_json(self.feedback_path, default=[])
        self._generated_outputs = self._load_json(self.generated_outputs_path, default=[])
        self._approval_log = self._load_json(self.approval_log_path, default=[])
        self._job_descriptions = self._load_json(self.job_descriptions_path, default=[])
        self._conversation_memory = self._load_json(self.conversation_memory_path, default=[])
        self._document_ingestion = self._load_json(self.document_ingestion_path, default=[])
        self._observability = self._load_json(self.observability_path, default=self._default_observability())
        self._audit_log = self._load_json(self.audit_log_path, default=[])
        self._profile = self._build_profile()

    @staticmethod
    def _load_json(path: Path, default: Any | None = None) -> Any:
        if not path.exists():
            if default is not None:
                return deepcopy(default)
            raise FileNotFoundError(path)
        with path.open('r', encoding='utf-8') as handle:
            return json.load(handle)

    @staticmethod
    def _write_json(path: Path, payload: Any) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('w', encoding='utf-8') as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)

    @staticmethod
    def _deep_merge(base: Any, override: Any) -> Any:
        if isinstance(base, dict) and isinstance(override, dict):
            merged = dict(base)
            for key, value in override.items():
                merged[key] = ProfileRepository._deep_merge(merged[key], value) if key in merged else value
            return merged
        return override

    @staticmethod
    def _slugify(value: str) -> str:
        return ''.join(ch.lower() if ch.isalnum() else '-' for ch in value).strip('-') or 'profile-mode'

    @staticmethod
    def _utc_now() -> str:
        return datetime.now(UTC).isoformat()

    @staticmethod
    def _default_observability() -> dict[str, Any]:
        return {
            'metrics': {
                'request_count': 0,
                'error_count': 0,
                'average_duration_ms': 0.0,
                'workflow_counts': {},
                'route_stats': {},
            },
            'recent_traces': [],
            'last_updated': None,
        }


<<<<<<< HEAD
    def _default_seed_profile(self) -> dict[str, Any]:
        return {
            'profile_core': {
                'full_name': '',
                'location': '',
                'default_language': 'en',
                'language_preference_rule': 'Ask the user which language to use, but default to English for most career outputs.',
                'headline_options': ['Automation Engineer', 'AI Engineer'],
                'target_roles': ['Automation Engineer', 'AI Engineer'],
                'markets': ['anywhere'],
                'work_models': ['remote', 'hybrid', 'onsite'],
                'salary_strategy': 'Ask the company to share the compensation range first and adapt the answer to role scope and responsibilities.',
                'summary': 'This workspace has not been configured yet. Upload your CV, project notes, recruiter threads, and job descriptions first.',
                'contact': {'email': '', 'phone': '', 'linkedin': '', 'github': ''},
                'languages': [],
            },
            'communication_rules': {
                'tone': ['warm', 'human', 'respectful'],
                'style': ['concise', 'personalized', 'professional but natural'],
                'must_not': ['invent facts', 'assume missing details', 'send messages automatically without approval'],
                'approval_required': True,
                'include_rationale': True,
                'include_sources': True,
                'salary_assertiveness_allowed': True,
                'certification_usage_rule': 'Mention certifications only when relevant to the role or to show sustained learning and commitment.',
            },
            'job_fit_preferences': {
                'positive_signals': ['good culture', 'transparency', 'respect', 'empathy', 'organization', 'technology alignment', 'salary fit', 'career progression', 'growth'],
                'negative_signals': ['disorganization', 'poor culture', 'lack of empathy', 'lack of respect', 'unclear expectations'],
                'weights': {
                    'role_and_technology_alignment': 30,
                    'seniority_alignment': 15,
                    'culture_and_organization': 20,
                    'work_model_and_location': 10,
                    'salary_transparency': 10,
                    'growth_potential': 10,
                    'red_flags_penalty': 5,
                },
            },
            'learning_style': {
                'preferred_order': ['big_picture', 'examples', 'theory', 'step_by_step', 'analogies', 'qa_scenarios'],
                'quiz_only_when_requested': True,
                'notes': 'Prefers big picture first, then examples, then theory, then step-by-step explanations, analogies, and Q&A scenarios.',
            },
        }

=======
>>>>>>> origin/Custumize-Prompt_pages
    def _blank_profile_template(self, seed_profile: dict[str, Any]) -> dict[str, Any]:
        full_name = self.user_id.replace('-', ' ').title()
        profile_core = dict(seed_profile.get('profile_core', {}))
        profile_core.update({
            'full_name': full_name,
            'location': '',
            'headline_options': ['Automation Engineer', 'AI Engineer'],
            'target_roles': ['Automation Engineer', 'AI Engineer'],
            'markets': ['anywhere'],
            'work_models': ['remote', 'hybrid', 'onsite'],
            'salary_strategy': 'Ask the company to share the compensation range first and adapt the answer to role scope and responsibilities.',
            'summary': 'This workspace has not been fully configured yet. Ingest your CV, project notes, and job history, then customize your profile.',
<<<<<<< HEAD
            'contact': {'email': '', 'phone': '', 'linkedin': '', 'github': ''},
            'languages': [],
=======
>>>>>>> origin/Custumize-Prompt_pages
        })
        return {
            'profile_core': profile_core,
            'communication_rules': dict(seed_profile.get('communication_rules', {})),
            'job_fit_preferences': dict(seed_profile.get('job_fit_preferences', {})),
            'learning_style': dict(seed_profile.get('learning_style', {})),
            'skills': {
                'automation_rpa': [],
                'ai_ml': [],
                'data': [],
                'backend_cloud_devops': [],
                'frontend_mobile': [],
                'other': [],
            },
            'education': [],
            'experiences': [],
            'projects': [],
            'certification_highlights': [],
        }

    def _default_profile_modes(self, profile: dict[str, Any]) -> list[dict[str, Any]]:
        options = profile.get('profile_core', {}).get('headline_options', [])
        defaults: list[dict[str, Any]] = []
        for name in options:
            key = self._slugify(name)
            defaults.append({
                'key': key,
                'name': name,
                'headline': name,
                'summary_focus': 'Default profile emphasis based on the selected headline option.',
                'priority_skills': [],
                'tone_overrides': [],
            })
        return defaults or [
            {
                'key': 'senior-rpa-engineer',
                'name': 'Senior RPA Engineer',
                'headline': 'Senior RPA Engineer',
                'summary_focus': 'Emphasize UiPath delivery, automation ownership, technical documentation, and stakeholder collaboration.',
                'priority_skills': ['UiPath Platform', 'VB.NET', 'Excel', 'Python'],
                'tone_overrides': ['warm', 'human'],
            },
            {
                'key': 'ai-engineer',
                'name': 'AI Engineer',
                'headline': 'AI Engineer',
                'summary_focus': 'Emphasize AI/ML projects, agent engineering, Python, retrieval, and experimentation.',
                'priority_skills': ['Python', 'LangChain', 'Vector Databases', 'PyTorch'],
                'tone_overrides': ['warm', 'analytical'],
            },
        ]

    def _build_profile(self) -> dict[str, Any]:
        profile = self._deep_merge(self._base_profile, self._overrides)
        profile.setdefault('profile_modes', self._default_profile_modes(profile))
        return profile

    def _default_presets(self) -> list[dict[str, Any]]:
        now = self._utc_now()
        return [
            {
                'id': 'preset_recruiter_warm_short',
                'kind': 'recruiter',
                'name': 'Warm recruiter reply',
                'description': 'Short, warm, factual recruiter reply.',
                'payload': {'company': '', 'job_title': '', 'recruiter_message': '', 'language': 'en', 'profile_mode': 'senior-rpa-engineer'},
                'created_at': now,
                'updated_at': now,
            },
            {
                'id': 'preset_cover_short',
                'kind': 'cover-letter',
                'name': 'Short personalized cover letter',
                'description': 'Concise cover letter baseline.',
                'payload': {'company': '', 'job_title': '', 'description': '', 'language': 'en', 'profile_mode': 'senior-rpa-engineer'},
                'created_at': now,
                'updated_at': now,
            },
            {
                'id': 'preset_jobfit_ai',
                'kind': 'job-fit',
                'name': 'AI engineer screening',
                'description': 'Use when screening AI-oriented vacancies.',
                'payload': {'company': '', 'job_title': '', 'description': '', 'language': 'en', 'profile_mode': 'ai-engineer'},
                'created_at': now,
                'updated_at': now,
            },
            {
                'id': 'preset_study_agents',
                'kind': 'study',
                'name': 'AI agents study mode',
                'description': 'Default study mode for agent topics with quiz off.',
                'payload': {'topic': 'AI agents', 'language': 'en', 'include_quiz': False, 'profile_mode': 'ai-engineer'},
                'created_at': now,
                'updated_at': now,
            },
        ]

    def get_profile(self) -> dict[str, Any]:
        return self._profile

    def get_chunks(self) -> list[dict[str, Any]]:
        active_runtime = [chunk for chunk in self._runtime_chunks if chunk.get('status', 'active') == 'active']
        return [*self._seed_chunks, *active_runtime]

    def get_chunk_count(self) -> int:
        return len(self.get_chunks())

    def list_documents(self, include_archived: bool = False) -> list[dict[str, Any]]:
        grouped: dict[str, dict[str, Any]] = {}
        for chunk in self._runtime_chunks:
            status = chunk.get('status', 'active')
            if status == 'deleted':
                continue
            if status == 'archived' and not include_archived:
                continue
            doc_id = chunk.get('document_id', chunk['id'])
            entry = grouped.setdefault(
                doc_id,
                {
                    'document_id': doc_id,
                    'label': chunk.get('document_label', chunk['label']),
                    'source': chunk.get('source', 'runtime'),
                    'source_type': chunk.get('source_type'),
                    'document_type': chunk.get('document_type'),
                    'language': chunk.get('language'),
                    'status': status,
                    'chunk_count': 0,
                    'tags': [],
                    'preview': chunk.get('text', '')[:180],
                    'created_at': chunk.get('created_at'),
                    'embedding_status': chunk.get('embedding_status', 'local_only'),
                },
            )
            entry['chunk_count'] += 1
            entry['tags'] = sorted(set(entry['tags']) | set(chunk.get('tags', [])))
        return sorted(grouped.values(), key=lambda item: item['label'].lower())

    def add_runtime_chunks(self, chunks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        normalized = []
        for chunk in chunks:
            item = dict(chunk)
            item.setdefault('status', 'active')
            item.setdefault('verified', True)
            item.setdefault('embedding_status', 'local_only')
            normalized.append(item)
        self._runtime_chunks.extend(normalized)
        self._write_json(self.user_chunks_path, self._runtime_chunks)
        return normalized

    def update_profile_overrides(self, payload: dict[str, Any]) -> dict[str, Any]:
        self._overrides = self._deep_merge(self._overrides, payload)
        self._write_json(self.overrides_path, self._overrides)
        self._profile = self._build_profile()
        return self._profile

    def create_draft(self, *, kind: str, title: str, input_payload: dict[str, Any], output_payload: dict[str, Any]) -> dict[str, Any]:
        now = self._utc_now()
        draft = {
            'id': f'draft_{uuid4().hex[:12]}',
            'kind': kind,
            'status': 'pending_approval',
            'title': title,
            'created_at': now,
            'updated_at': now,
            'input_payload': input_payload,
            'output_payload': output_payload,
            'notes': None,
        }
        self._drafts.insert(0, draft)
        self._write_json(self.drafts_path, self._drafts)
        return draft

    def list_drafts(self, status: str | None = None) -> list[dict[str, Any]]:
        drafts = self._drafts
        if status:
            drafts = [draft for draft in drafts if draft['status'] == status]
        return drafts

    def get_draft_count(self) -> int:
        return len(self._drafts)

    def update_draft_status(self, draft_id: str, status: str, notes: str | None = None) -> dict[str, Any]:
        for draft in self._drafts:
            if draft['id'] == draft_id:
                draft['status'] = status
                draft['notes'] = notes
                draft['updated_at'] = self._utc_now()
                self._write_json(self.drafts_path, self._drafts)
                for item in self._generated_outputs:
                    if item.get('draft_id') == draft_id:
                        item['approval_state'] = status
                        item['updated_at'] = draft['updated_at']
                self._write_json(self.generated_outputs_path, self._generated_outputs)
                return draft
        raise KeyError(draft_id)

    def update_document_status(self, document_id: str, status: str) -> dict[str, Any]:
        matched = False
        changed_at = self._utc_now()
        for chunk in self._runtime_chunks:
            if chunk.get('document_id', chunk.get('id')) == document_id:
                chunk['status'] = status
                chunk['updated_at'] = changed_at
                matched = True
        if not matched:
            raise KeyError(document_id)
        self._write_json(self.user_chunks_path, self._runtime_chunks)
        self.update_document_ingestion(document_id=document_id, status=status)
        docs = self.list_documents(include_archived=True)
        for doc in docs:
            if doc['document_id'] == document_id:
                return doc
        return {'document_id': document_id, 'status': status, 'updated_at': changed_at}

    def archive_document(self, document_id: str) -> dict[str, Any]:
        return self.update_document_status(document_id, 'archived')

    def restore_document(self, document_id: str) -> dict[str, Any]:
        return self.update_document_status(document_id, 'active')

    def delete_document(self, document_id: str) -> dict[str, Any]:
        matched = False
        changed_at = self._utc_now()
        for chunk in self._runtime_chunks:
            if chunk.get('document_id', chunk.get('id')) == document_id:
                chunk['status'] = 'deleted'
                chunk['updated_at'] = changed_at
                matched = True
        if not matched:
            raise KeyError(document_id)
        self._write_json(self.user_chunks_path, self._runtime_chunks)
        self.update_document_ingestion(document_id=document_id, status='deleted')
        return {'document_id': document_id, 'status': 'deleted', 'updated_at': changed_at}

    def list_presets(self, kind: str | None = None) -> list[dict[str, Any]]:
        presets = self._presets
        if kind:
            presets = [preset for preset in presets if preset['kind'] == kind]
        return presets

    def create_preset(self, *, kind: str, name: str, payload: dict[str, Any], description: str | None = None) -> dict[str, Any]:
        now = self._utc_now()
        preset = {
            'id': f'preset_{uuid4().hex[:12]}',
            'kind': kind,
            'name': name,
            'description': description,
            'payload': payload,
            'created_at': now,
            'updated_at': now,
        }
        self._presets.insert(0, preset)
        self._write_json(self.presets_path, self._presets)
        return preset

    def add_feedback(self, payload: dict[str, Any]) -> dict[str, Any]:
        item = {'id': f'feedback_{uuid4().hex[:12]}', 'created_at': self._utc_now(), **payload}
        self._feedback.insert(0, item)
        self._write_json(self.feedback_path, self._feedback)
        return item

    def get_feedback_count(self) -> int:
        return len(self._feedback)

    def create_generated_output(
        self,
        *,
        request_type: str,
        profile_mode: str,
        draft_text: str | None,
        request_payload: dict[str, Any],
        response_payload: dict[str, Any],
        draft_id: str | None = None,
        trace_id: str | None = None,
        title: str | None = None,
    ) -> dict[str, Any]:
        now = self._utc_now()
        item = {
            'id': f'output_{uuid4().hex[:12]}',
            'request_type': request_type,
            'title': title or request_type,
            'draft_text': draft_text,
            'timestamp': now,
            'updated_at': now,
            'profile_mode': profile_mode,
            'approval_state': 'pending_approval' if draft_id else 'not_required',
            'draft_id': draft_id,
            'trace_id': trace_id,
            'request_payload': request_payload,
            'response_payload': response_payload,
        }
        self._generated_outputs.insert(0, item)
        self._write_json(self.generated_outputs_path, self._generated_outputs)
        return item

    def list_generated_outputs(self, request_type: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
        items = self._generated_outputs
        if request_type:
            items = [item for item in items if item['request_type'] == request_type]
        return items[:limit]

    def add_approval_log(
        self,
        *,
        item_id: str,
        approver: str | None,
        approval_state: str,
        notes: str | None = None,
        final_sent_version: str | None = None,
        trace_id: str | None = None,
    ) -> dict[str, Any]:
        item = {
            'id': f'approval_{uuid4().hex[:12]}',
            'item_id': item_id,
            'approver': approver,
            'approved_at': self._utc_now(),
            'approval_state': approval_state,
            'notes': notes,
            'final_sent_version': final_sent_version,
            'trace_id': trace_id,
        }
        self._approval_log.insert(0, item)
        self._write_json(self.approval_log_path, self._approval_log)
        return item

    def list_approval_log(self, limit: int = 50) -> list[dict[str, Any]]:
        return self._approval_log[:limit]

    def upsert_job_description(
        self,
        *,
        company: str | None,
        title: str,
        raw_description: str,
        parsed_metadata: dict[str, Any],
        fit_score: int | None = None,
        trace_id: str | None = None,
    ) -> dict[str, Any]:
        now = self._utc_now()
        normalized_company = (company or '').strip().lower()
        normalized_title = title.strip().lower()
        for item in self._job_descriptions:
            if item.get('company_normalized') == normalized_company and item.get('title_normalized') == normalized_title and item.get('raw_description') == raw_description:
                item['parsed_metadata'] = parsed_metadata
                item.setdefault('fit_score_history', []).insert(0, {'timestamp': now, 'score': fit_score, 'trace_id': trace_id})
                item['updated_at'] = now
                self._write_json(self.job_descriptions_path, self._job_descriptions)
                return item
        item = {
            'id': f'job_{uuid4().hex[:12]}',
            'company': company,
            'company_normalized': normalized_company,
            'title': title,
            'title_normalized': normalized_title,
            'raw_description': raw_description,
            'parsed_metadata': parsed_metadata,
            'fit_score_history': [{'timestamp': now, 'score': fit_score, 'trace_id': trace_id}],
            'created_at': now,
            'updated_at': now,
        }
        self._job_descriptions.insert(0, item)
        self._write_json(self.job_descriptions_path, self._job_descriptions)
        return item

    def list_job_descriptions(self, limit: int = 50) -> list[dict[str, Any]]:
        return self._job_descriptions[:limit]

    def add_conversation_memory(
        self,
        *,
        memory_type: str,
        label: str,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        item = {
            'id': f'memory_{uuid4().hex[:12]}',
            'memory_type': memory_type,
            'label': label,
            'content': content,
            'metadata': metadata or {},
            'created_at': self._utc_now(),
        }
        self._conversation_memory.insert(0, item)
        self._write_json(self.conversation_memory_path, self._conversation_memory)
        return item

    def list_conversation_memory(self, limit: int = 50) -> list[dict[str, Any]]:
        return self._conversation_memory[:limit]

    def add_document_ingestion(self, payload: dict[str, Any]) -> dict[str, Any]:
        item = {
            'id': f'ingestion_{uuid4().hex[:12]}',
            'created_at': self._utc_now(),
            'updated_at': self._utc_now(),
            'version': 1,
            'embedding_status': payload.get('embedding_status', 'local_only'),
            'status': payload.get('status', 'active'),
            **payload,
        }
        self._document_ingestion.insert(0, item)
        self._write_json(self.document_ingestion_path, self._document_ingestion)
        return item

    def update_document_ingestion(self, *, document_id: str, **updates: Any) -> dict[str, Any] | None:
        for item in self._document_ingestion:
            if item.get('document_id') == document_id:
                item.update(updates)
                item['updated_at'] = self._utc_now()
                self._write_json(self.document_ingestion_path, self._document_ingestion)
                return item
        return None

    def mark_documents_embedding_status(self, document_ids: list[str] | None, embedding_status: str) -> None:
        targets = set(document_ids or [])
        now = self._utc_now()
        for item in self._document_ingestion:
            if not targets or item.get('document_id') in targets:
                item['embedding_status'] = embedding_status
                item['updated_at'] = now
        self._write_json(self.document_ingestion_path, self._document_ingestion)
        for chunk in self._runtime_chunks:
            if not targets or chunk.get('document_id') in targets:
                chunk['embedding_status'] = embedding_status
                chunk['updated_at'] = now
        self._write_json(self.user_chunks_path, self._runtime_chunks)

    def list_document_ingestion(self, limit: int = 100) -> list[dict[str, Any]]:
        return self._document_ingestion[:limit]

    def add_audit_event(
        self,
        *,
        category: str,
        action: str,
        actor: str | None,
        status: str,
        trace_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        item = {
            'id': f'audit_{uuid4().hex[:12]}',
            'timestamp': self._utc_now(),
            'category': category,
            'action': action,
            'actor': actor,
            'status': status,
            'trace_id': trace_id,
            'metadata': metadata or {},
        }
        self._audit_log.insert(0, item)
        self._write_json(self.audit_log_path, self._audit_log)
        return item

    def list_audit_events(self, limit: int = 100) -> list[dict[str, Any]]:
        return self._audit_log[:limit]

    def record_request_trace(self, payload: dict[str, Any]) -> None:
        metrics = self._observability.setdefault('metrics', self._default_observability()['metrics'])
        metrics['request_count'] = int(metrics.get('request_count', 0)) + 1
        if int(payload.get('status_code', 200)) >= 400:
            metrics['error_count'] = int(metrics.get('error_count', 0)) + 1
        total_requests = max(int(metrics.get('request_count', 1)), 1)
        current_avg = float(metrics.get('average_duration_ms', 0.0))
        duration = float(payload.get('duration_ms', 0.0))
        metrics['average_duration_ms'] = round(((current_avg * (total_requests - 1)) + duration) / total_requests, 2)
        route_key = f"{payload.get('method', 'GET')} {payload.get('path', '/') }"
        route_stats = metrics.setdefault('route_stats', {})
        route = route_stats.setdefault(route_key, {'count': 0, 'errors': 0, 'avg_duration_ms': 0.0, 'last_status_code': None, 'last_seen': None})
        route['count'] += 1
        if int(payload.get('status_code', 200)) >= 400:
            route['errors'] += 1
        route['avg_duration_ms'] = round(((route['avg_duration_ms'] * (route['count'] - 1)) + duration) / route['count'], 2)
        route['last_status_code'] = payload.get('status_code')
        route['last_seen'] = payload.get('timestamp')
        if payload.get('path', '').startswith('/job-fit'):
            wf = 'job-fit'
        elif payload.get('path', '').startswith('/writing/recruiter-reply'):
            wf = 'recruiter'
        elif payload.get('path', '').startswith('/writing/cover-letter'):
            wf = 'cover-letter'
        elif payload.get('path', '').startswith('/study'):
            wf = 'study'
        else:
            wf = None
        if wf:
            metrics.setdefault('workflow_counts', {})[wf] = int(metrics.setdefault('workflow_counts', {}).get(wf, 0)) + 1
        recent = self._observability.setdefault('recent_traces', [])
        recent.insert(0, payload)
        del recent[100:]
        self._observability['last_updated'] = self._utc_now()
        self._write_json(self.observability_path, self._observability)

    def get_observability_summary(self) -> dict[str, Any]:
        return {
            'user_id': self.user_id,
            'metrics': self._observability.get('metrics', {}),
            'recent_traces': self._observability.get('recent_traces', [])[:50],
            'recent_audit_events': self._audit_log[:50],
            'counts': {
                'documents': len(self.list_documents(include_archived=True)),
                'drafts': len(self._drafts),
                'generated_outputs': len(self._generated_outputs),
                'approval_log': len(self._approval_log),
                'job_descriptions': len(self._job_descriptions),
                'conversation_memory': len(self._conversation_memory),
                'document_ingestion': len(self._document_ingestion),
                'feedback': len(self._feedback),
            },
        }


@lru_cache(maxsize=32)
def get_profile_repository(user_id: str = 'gustavo') -> ProfileRepository:
    return ProfileRepository(user_id=user_id)
