from __future__ import annotations

from app.core.auth import AuthContext
from app.core.config import Settings
from app.core.runtime_context import get_runtime_context
from app.models.admin import ObservabilitySummaryResponse, PineconeSyncResponse, ProviderStatusResponse
from app.models.common import SourceItem, StandardResponseMeta
from app.models.documents import (
    DocumentActionResponse,
    DocumentIngestResponse,
    DocumentIngestTextRequest,
    DocumentListResponse,
    DocumentRecord,
)
from app.models.drafts import DraftListResponse, DraftRecord
from app.models.feedback import FeedbackRequest, FeedbackResponse
from app.models.job_fit import JobFitRequest, JobFitResponse
from app.models.observability import (
    ApprovalLogRecord,
    AuditLogRecord,
    ConversationMemoryRecord,
    DocumentIngestionRecord,
    GeneratedOutputRecord,
    JobDescriptionRecord,
)
from app.models.presets import PresetCreateRequest, PresetListResponse, PresetRecord
from app.models.profile import ProfileCustomizationRequest, ProfileResponse
from app.models.study import StudyRequest, StudyResponse
from app.models.writing import (
    CoverLetterRequest,
    CoverLetterResponse,
    RecruiterReplyRequest,
    RecruiterReplyResponse,
)
from app.repositories.profile_repository import ProfileRepository
from app.services.ingestion import IngestionService
from app.services.llm import LLMService
from app.services.retrieval import KeywordRetriever, PineconeRetriever
from app.services.scoring import JobFitScoringService
from app.services.study import StudyService
from app.services.writer import WritingService


class CareerCopilotOrchestrator:
    def __init__(self, repository: ProfileRepository, settings: Settings | None = None, auth_context: AuthContext | None = None) -> None:
        from app.core.config import get_settings
        self.repository = repository
        self.settings = settings or get_settings()
        self.auth_context = auth_context or AuthContext(user_id=repository.user_id, actor=repository.user_id, role='owner', authenticated=False)
        self.profile = repository.get_profile()
        self.pinecone = PineconeRetriever(repository, self.settings)
        self.retriever = self.pinecone if self.settings.use_pinecone else KeywordRetriever(repository)
        self.llm = LLMService(self.settings)
        self.ingestion = IngestionService(repository)
        self.scoring = JobFitScoringService(self.profile)
        self.writer = WritingService(self.profile, self.retriever, repository, self.llm)
        self.study = StudyService(self.profile, self.retriever, self.llm)

    def _runtime(self):
        return get_runtime_context()

    def _store_generated_output(self, *, request_type: str, profile_mode: str, draft_text: str | None, request_payload: dict, response_payload: dict, draft_id: str | None, title: str) -> None:
        runtime = self._runtime()
        self.repository.create_generated_output(
            request_type=request_type,
            profile_mode=profile_mode,
            draft_text=draft_text,
            request_payload=request_payload,
            response_payload=response_payload,
            draft_id=draft_id,
            trace_id=runtime.trace_id,
            title=title,
        )

    def get_profile(self) -> ProfileResponse:
        return ProfileResponse(**self.profile)

    def update_profile_customization(self, request: ProfileCustomizationRequest) -> ProfileResponse:
        updated = self.repository.update_profile_overrides(request.model_dump(exclude_none=True))
        self.profile = updated
        self.scoring = JobFitScoringService(self.profile)
        self.writer = WritingService(self.profile, self.retriever, self.repository, self.llm)
        self.study = StudyService(self.profile, self.retriever, self.llm)
        return ProfileResponse(**updated)

    def get_provider_status(self) -> ProviderStatusResponse:
        return ProviderStatusResponse(
            llm_enabled=self.llm.is_enabled(),
            llm_provider=self.settings.llm_provider,
            llm_model=self.settings.llm_model,
            pinecone_enabled=self.pinecone.enabled(),
            pinecone_index=self.settings.pinecone_index,
            pinecone_namespace=self.settings.pinecone_namespace,
            pinecone_host_known=bool(self.settings.pinecone_index_host),
            auth_enabled=self.settings.auth_enabled,
            user_id=self.auth_context.user_id,
            chunk_count=self.repository.get_chunk_count(),
            draft_count=self.repository.get_draft_count(),
            generated_output_count=len(self.repository.list_generated_outputs()),
            approval_count=len(self.repository.list_approval_log()),
            feedback_count=self.repository.get_feedback_count(),
        )

    def get_observability_summary(self) -> ObservabilitySummaryResponse:
        return ObservabilitySummaryResponse(**self.repository.get_observability_summary())

    def list_generated_outputs(self, request_type: str | None = None) -> list[GeneratedOutputRecord]:
        return [GeneratedOutputRecord(**item) for item in self.repository.list_generated_outputs(request_type=request_type)]

    def list_approval_log(self) -> list[ApprovalLogRecord]:
        return [ApprovalLogRecord(**item) for item in self.repository.list_approval_log()]

    def list_job_descriptions(self) -> list[JobDescriptionRecord]:
        return [JobDescriptionRecord(**item) for item in self.repository.list_job_descriptions()]

    def list_conversation_memory(self) -> list[ConversationMemoryRecord]:
        return [ConversationMemoryRecord(**item) for item in self.repository.list_conversation_memory()]

    def list_document_ingestion(self) -> list[DocumentIngestionRecord]:
        return [DocumentIngestionRecord(**item) for item in self.repository.list_document_ingestion()]

    def list_audit_events(self) -> list[AuditLogRecord]:
        return [AuditLogRecord(**item) for item in self.repository.list_audit_events()]

    def sync_pinecone(self) -> PineconeSyncResponse:
        payload = self.pinecone.sync_repository_chunks()
        self.repository.mark_documents_embedding_status(None, 'synced')
        return PineconeSyncResponse(**payload)

    def ingest_text(self, request: DocumentIngestTextRequest) -> DocumentIngestResponse:
        result = self.ingestion.ingest_text(
            label=request.label,
            text=request.text,
            source_type=request.source_type,
            document_type=request.document_type,
            language=request.language,
            tags=request.tags,
        )
        auto_synced = False
        if request.auto_sync_pinecone and self.pinecone.enabled():
            self.pinecone.sync_repository_chunks()
            self.repository.mark_documents_embedding_status([result.document_id], 'synced')
            auto_synced = True
        self.repository.add_audit_event(category='ingestion', action='ingest_text', actor=self.auth_context.actor, status='success', trace_id=self._runtime().trace_id, metadata={'document_id': result.document_id, 'label': result.label})
        return DocumentIngestResponse(
            document_id=result.document_id,
            label=result.label,
            source=result.source,
            chunks_created=result.chunks_created,
            auto_synced_to_pinecone=auto_synced,
        )

    def ingest_upload(self, *, filename: str, raw_bytes: bytes, source_type: str, document_type: str, language: str, tags: list[str] | None, auto_sync_pinecone: bool) -> DocumentIngestResponse:
        result = self.ingestion.ingest_upload(filename=filename, raw_bytes=raw_bytes, source_type=source_type, document_type=document_type, language=language, tags=tags)
        auto_synced = False
        if auto_sync_pinecone and self.pinecone.enabled():
            self.pinecone.sync_repository_chunks()
            self.repository.mark_documents_embedding_status([result.document_id], 'synced')
            auto_synced = True
        self.repository.add_audit_event(category='ingestion', action='ingest_upload', actor=self.auth_context.actor, status='success', trace_id=self._runtime().trace_id, metadata={'document_id': result.document_id, 'label': result.label, 'filename': filename})
        return DocumentIngestResponse(
            document_id=result.document_id,
            label=result.label,
            source=result.source,
            chunks_created=result.chunks_created,
            auto_synced_to_pinecone=auto_synced,
        )

    def list_documents(self, include_archived: bool = False) -> DocumentListResponse:
        return DocumentListResponse(documents=[DocumentRecord(**doc) for doc in self.repository.list_documents(include_archived=include_archived)])

    def archive_document(self, document_id: str) -> DocumentActionResponse:
        item = self.repository.archive_document(document_id)
        self.repository.add_audit_event(category='document', action='archive', actor=self.auth_context.actor, status='success', trace_id=self._runtime().trace_id, metadata={'document_id': document_id})
        return DocumentActionResponse(document_id=document_id, status=item.get('status', 'archived'), message='Document archived and excluded from retrieval.')

    def restore_document(self, document_id: str) -> DocumentActionResponse:
        item = self.repository.restore_document(document_id)
        self.repository.add_audit_event(category='document', action='restore', actor=self.auth_context.actor, status='success', trace_id=self._runtime().trace_id, metadata={'document_id': document_id})
        return DocumentActionResponse(document_id=document_id, status=item.get('status', 'active'), message='Document restored to active retrieval.')

    def delete_document(self, document_id: str) -> DocumentActionResponse:
        item = self.repository.delete_document(document_id)
        self.repository.add_audit_event(category='document', action='delete', actor=self.auth_context.actor, status='success', trace_id=self._runtime().trace_id, metadata={'document_id': document_id})
        return DocumentActionResponse(document_id=document_id, status=item.get('status', 'deleted'), message='Document deleted from active knowledge storage.')

    def list_drafts(self, status: str | None = None) -> DraftListResponse:
        return DraftListResponse(drafts=[DraftRecord(**draft) for draft in self.repository.list_drafts(status=status)])

    def approve_draft(self, draft_id: str, notes: str | None = None) -> DraftRecord:
        draft = self.repository.update_draft_status(draft_id, 'approved', notes=notes)
        self.repository.add_approval_log(item_id=draft_id, approver=self.auth_context.actor, approval_state='approved', notes=notes, final_sent_version=draft.get('output_payload', {}).get('draft'), trace_id=self._runtime().trace_id)
        return DraftRecord(**draft)

    def reject_draft(self, draft_id: str, notes: str | None = None) -> DraftRecord:
        draft = self.repository.update_draft_status(draft_id, 'rejected', notes=notes)
        self.repository.add_approval_log(item_id=draft_id, approver=self.auth_context.actor, approval_state='rejected', notes=notes, final_sent_version=draft.get('output_payload', {}).get('draft'), trace_id=self._runtime().trace_id)
        return DraftRecord(**draft)

    def list_presets(self, kind: str | None = None) -> PresetListResponse:
        return PresetListResponse(presets=[PresetRecord(**item) for item in self.repository.list_presets(kind=kind)])

    def create_preset(self, request: PresetCreateRequest) -> PresetRecord:
        return PresetRecord(**self.repository.create_preset(kind=request.kind, name=request.name, description=request.description, payload=request.payload))

    def record_feedback(self, request: FeedbackRequest) -> FeedbackResponse:
        item = self.repository.add_feedback(request.model_dump())
        return FeedbackResponse(feedback_id=item['id'])

    def analyze_job_fit(self, request: JobFitRequest) -> JobFitResponse:
        runtime = self._runtime()
        chunks = self.retriever.search(
<<<<<<< HEAD
            query=f"{request.job_title} {request.company or ''} {request.description} {request.profile_mode}",
=======
            query=f"{request.job_title} {request.company or ''} {request.description} {request.profile_mode} {request.focus_area or ''} {request.desired_outcome or ''}",
>>>>>>> origin/Custumize-Prompt_pages
            top_k=6,
        )
        breakdown = self.scoring.analyze(
            job_title=request.job_title,
            description=request.description,
            profile_mode=request.profile_mode,
<<<<<<< HEAD
=======
            focus_area=request.focus_area,
            desired_outcome=request.desired_outcome,
>>>>>>> origin/Custumize-Prompt_pages
        )
        provider = self.llm.provider if self.llm.is_enabled() else None
        model = self.llm.model if self.llm.is_enabled() else None
        response = JobFitResponse(
            meta=StandardResponseMeta(mode='career', profile_mode=request.profile_mode, trace_id=runtime.trace_id, llm_provider=provider, llm_model=model),
            numeric_score=breakdown.numeric_score,
            rating=breakdown.rating,
            recommended_action=breakdown.recommended_action,
            matched_strengths=breakdown.matched_strengths,
            matched_skills=breakdown.matched_skills,
            gaps_or_open_questions=breakdown.gaps_or_open_questions,
            positive_signals=breakdown.positive_signals,
            negative_signals=breakdown.negative_signals,
            recruiter_angle=breakdown.recruiter_angle,
            rationale=breakdown.rationale,
            score_breakdown=breakdown.score_breakdown,
            matched_experiences=breakdown.matched_experiences,
            matched_projects=breakdown.matched_projects,
            confidence=breakdown.confidence,
            sources_used=[
                SourceItem(
                    id=chunk.id,
                    label=chunk.label,
                    source=chunk.source,
                    excerpt=chunk.text[:220],
                    document_id=chunk.document_id,
                    source_type=chunk.source_type,
                    document_type=chunk.document_type,
                    chunk_type=getattr(chunk, 'chunk_type', None),
                    role_family=getattr(chunk, 'role_family', None),
                    verified=getattr(chunk, 'verified', None),
                    language=getattr(chunk, 'language', None),
                    tags=chunk.tags or [],
                    score=chunk.score,
                )
                for chunk in chunks
            ],
        )
        self.repository.upsert_job_description(company=request.company, title=request.job_title, raw_description=request.description, parsed_metadata={'language': request.language, 'profile_mode': request.profile_mode, 'matched_skills': breakdown.matched_skills, 'rating': breakdown.rating}, fit_score=breakdown.numeric_score, trace_id=runtime.trace_id)
        self._store_generated_output(request_type='job_fit', profile_mode=request.profile_mode, draft_text=None, request_payload=request.model_dump(), response_payload=response.model_dump(mode='json'), draft_id=None, title=f'Job fit — {request.job_title}')
        return response

    def generate_recruiter_reply(self, request: RecruiterReplyRequest) -> RecruiterReplyResponse:
        response = self.writer.generate_recruiter_reply(request)
        runtime = self._runtime()
        self.repository.add_conversation_memory(memory_type='recruiter_thread', label=f"{request.company or 'unknown'} / {request.job_title or 'unknown'}", content=request.recruiter_message, metadata={'company': request.company, 'job_title': request.job_title, 'profile_mode': request.profile_mode, 'trace_id': runtime.trace_id})
        self._store_generated_output(request_type='recruiter_reply', profile_mode=request.profile_mode, draft_text=response.draft, request_payload=request.model_dump(), response_payload=response.model_dump(mode='json'), draft_id=response.approval.draft_id, title=f"Recruiter reply — {request.job_title or request.company or 'new conversation'}")
        return response

    def generate_cover_letter(self, request: CoverLetterRequest) -> CoverLetterResponse:
        response = self.writer.generate_cover_letter(request)
        self.repository.upsert_job_description(company=request.company, title=request.job_title, raw_description=request.description, parsed_metadata={'language': request.language, 'profile_mode': request.profile_mode, 'request_type': 'cover_letter'}, fit_score=None, trace_id=self._runtime().trace_id)
        self._store_generated_output(request_type='cover_letter', profile_mode=request.profile_mode, draft_text=response.draft, request_payload=request.model_dump(), response_payload=response.model_dump(mode='json'), draft_id=response.approval.draft_id, title=f'Cover letter — {request.company} / {request.job_title}')
        return response

    def explain_topic(self, request: StudyRequest) -> StudyResponse:
        response = self.study.explain(request)
        self._store_generated_output(request_type='study', profile_mode=request.profile_mode, draft_text=None, request_payload=request.model_dump(), response_payload=response.model_dump(mode='json'), draft_id=None, title=f'Study — {request.topic}')
        return response
