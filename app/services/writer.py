from __future__ import annotations

from app.core.runtime_context import get_runtime_context
from app.models.common import ApprovalInfo, SourceItem, StandardResponseMeta
from app.models.writing import CoverLetterRequest, CoverLetterResponse, RecruiterReplyRequest, RecruiterReplyResponse
from app.repositories.profile_repository import ProfileRepository
from app.services.llm import LLMService
from app.services.retrieval import KeywordRetriever


class WritingService:
    def __init__(self, profile: dict, retriever: KeywordRetriever, repository: ProfileRepository, llm: LLMService | None = None) -> None:
        self.profile = profile
        self.retriever = retriever
        self.repository = repository
        self.llm = llm

    def _meta(self, profile_mode: str) -> StandardResponseMeta:
        runtime = get_runtime_context()
        provider = self.llm.provider if self.llm and self.llm.is_enabled() else None
        model = self.llm.model if self.llm and self.llm.is_enabled() else None
        return StandardResponseMeta(mode='career', profile_mode=profile_mode, trace_id=runtime.trace_id, llm_provider=provider, llm_model=model)

    def _resolve_profile_mode(self, profile_mode: str) -> dict:
        for mode in self.profile.get('profile_modes', []):
            if profile_mode in {mode.get('key'), mode.get('name')}:
                return mode
        return {'key': profile_mode, 'name': profile_mode, 'headline': profile_mode, 'summary_focus': '', 'priority_skills': [], 'tone_overrides': []}

    @staticmethod
    def _to_sources(chunks) -> list[SourceItem]:
        return [
            SourceItem(
                id=chunk.id,
                label=chunk.label,
                source=chunk.source,
                excerpt=chunk.text[:220],
                document_id=getattr(chunk, 'document_id', None),
                source_type=getattr(chunk, 'source_type', None),
                document_type=getattr(chunk, 'document_type', None),
                chunk_type=getattr(chunk, 'chunk_type', None),
                role_family=getattr(chunk, 'role_family', None),
                verified=getattr(chunk, 'verified', None),
                language=getattr(chunk, 'language', None),
                tags=getattr(chunk, 'tags', []) or [],
                score=getattr(chunk, 'score', None),
            )
            for chunk in chunks
        ]

    @staticmethod
    def _context(chunks) -> str:
        return '\n\n'.join(
            f"[{idx + 1}] {chunk.label} | {chunk.source} | doc_type={getattr(chunk, 'document_type', None)} | chunk_type={getattr(chunk, 'chunk_type', None)} | role_family={getattr(chunk, 'role_family', None)} | tags={','.join(getattr(chunk, 'tags', []) or [])}\n{chunk.text}"
            for idx, chunk in enumerate(chunks)
        )

    @staticmethod
    def _template_hint(template_draft: str | None) -> str:
        if not template_draft:
            return ''
        compact = ' '.join(template_draft.strip().split())
        return compact[:800]

    @staticmethod
    def _extract_template_parts(template_draft: str | None) -> tuple[str | None, str | None]:
        if not template_draft:
            return None, None
        lines = [line.strip() for line in template_draft.splitlines() if line.strip()]
        if not lines:
            return None, None
        greeting = lines[0] if len(lines[0]) <= 120 else None
        closing = '\n'.join(lines[-2:]) if len(lines) >= 2 else lines[-1]
        return greeting, closing

    @staticmethod
    def _source_evidence(chunks) -> list[str]:
        evidence = []
        for chunk in chunks[:4]:
            sentence = chunk.text.strip().split('. ')[0].strip()
            if sentence:
                evidence.append(f"{chunk.label}: {sentence[:160]}")
        return evidence

    def generate_recruiter_reply(self, request: RecruiterReplyRequest) -> RecruiterReplyResponse:
        mode = self._resolve_profile_mode(request.profile_mode)
        chunks = self.retriever.search(
<<<<<<< HEAD
            query=f"{request.job_title or ''} {request.company or ''} {request.recruiter_message} {request.profile_mode} {' '.join(mode.get('priority_skills', []))}",
=======
            query=f"{request.job_title or ''} {request.company or ''} {request.recruiter_message} {request.profile_mode} {request.tone or ''} {request.application_type or ''} {request.key_points or ''} {' '.join(mode.get('priority_skills', []))}",
>>>>>>> origin/Custumize-Prompt_pages
            top_k=5,
        )
        msg = request.recruiter_message.lower()
        wants_salary = any(term in msg for term in ['salary', 'compensation', 'gross', 'package', 'expectation'])
        wants_availability = any(term in msg for term in ['availability', 'interview', 'meeting', 'call'])

        follow_up_questions = []
        if not request.job_title:
            follow_up_questions.append('What is the exact job title?')
        if not request.company:
            follow_up_questions.append('Which company or client is this for?')

        evidence_map = self._source_evidence(chunks)
        draft = ''
        llm_used = False
        if self.llm and self.llm.is_enabled():
            system_prompt = (
                'You write recruiter replies for Gustavo Monteiro. Use only the provided context. '
                'Do not invent facts. Keep the tone warm, human, concise, and professional. '
<<<<<<< HEAD
=======
                'Use at least one specific detail from the retrieved context, such as a project name, technology, role focus, or outcome. '
                'If the role is RPA, UiPath, automation, or AI-related, mention the candidate’s automation delivery and stakeholder collaboration experience. '
>>>>>>> origin/Custumize-Prompt_pages
                'If compensation is mentioned, do not state a fixed salary expectation first; '
                'say that compensation depends on role scope, responsibilities, team setup, and total package, and ask for the gross salary range. '
                'Acknowledge the role if known. Return only the message draft.'
            )
            user_prompt = (
                f"Language: {request.language}\n"
                f"Profile mode: {mode.get('name')}\n"
                f"Profile mode focus: {mode.get('summary_focus')}\n"
                f"Priority skills: {', '.join(mode.get('priority_skills', []))}\n"
<<<<<<< HEAD
=======
                f"Tone preference: {request.tone or 'Auto'}\n"
                f"Reply type: {request.application_type or 'Auto'}\n"
                f"Key points to mention: {request.key_points or 'None'}\n"
>>>>>>> origin/Custumize-Prompt_pages
                f"Company: {request.company or 'Unknown'}\n"
                f"Job title: {request.job_title or 'Unknown'}\n"
                f"Recruiter message:\n{request.recruiter_message}\n\n"
                f"Context about Gustavo:\n{self._context(chunks)}\n\n"
                f"Saved template guidance (use only as style/structure guidance, not as a source of facts):\n{self._template_hint(request.template_draft)}"
            )
            try:
                draft = self.llm.generate_text(system_prompt=system_prompt, user_prompt=user_prompt).text
                llm_used = True
            except Exception:
                draft = ''

        if not draft:
            template_greeting, template_closing = self._extract_template_parts(request.template_draft)
            opening = template_greeting or ('Hi, thank you for reaching out.' if request.language.lower().startswith('en') else 'Olá, obrigado pelo contacto.')
            role_line = ''
            if request.job_title:
                role_line = f" The {request.job_title} opportunity sounds interesting"
                if request.company:
                    role_line += f" at {request.company}"
                role_line += '.'

            body_parts = [f"My background spans automation, software engineering, and AI-related work, with emphasis on {mode.get('headline') or request.profile_mode}."]
<<<<<<< HEAD
=======
            if request.key_points:
                body_parts.append(f"Key strengths to highlight: {request.key_points}.")
>>>>>>> origin/Custumize-Prompt_pages
            if wants_salary:
                body_parts.append('Regarding compensation, it usually depends on the role scope, responsibilities, team setup, and overall package. It would help to understand the gross salary range budgeted for the position.')
            if wants_availability:
                body_parts.append('I would be glad to continue the conversation and align on the role scope, team context, and expectations.')
            if not wants_salary and not wants_availability:
                body_parts.append('I would be happy to learn more about the responsibilities, team structure, technology stack, and expected impact.')
<<<<<<< HEAD
=======
            if request.application_type:
                application_type = request.application_type.lower()
                if application_type == 'follow-up':
                    body_parts.insert(0, 'Following up on your message, I wanted to ensure I fully understand the opportunity and how my background fits.')
                elif application_type == 'candidate response':
                    body_parts.insert(0, 'Thank you for reaching out and sharing the opportunity. I wanted to follow up with a quick note on my background and availability.')

            if request.tone:
                tone = request.tone.lower()
                if tone == 'direct and confident':
                    opening = template_greeting or 'Hi, thanks for reaching out. I am interested and would like to confirm the scope, team, and compensation range.'
                elif tone == 'warm and conversational':
                    opening = template_greeting or 'Hi there, thanks for reaching out! I appreciate the opportunity and would love to learn more.'
                elif tone == 'professional':
                    opening = template_greeting or 'Hello, thank you for reaching out.'
                else:
                    opening = template_greeting or ('Hi, thank you for reaching out.' if request.language.lower().startswith('en') else 'Olá, obrigado pelo contacto.')
>>>>>>> origin/Custumize-Prompt_pages

            closing = template_closing or 'Thank you,\nGustavo Monteiro'
            draft = opening + role_line + '\n\n' + ' '.join(body_parts) + '\n\n' + closing

        rationale = (
            'Reply stayed warm and human, grounded the message in retrieved profile evidence, and applied the salary strategy only when compensation was mentioned. '
            + ('A real LLM draft was used with retrieval-grounded context. ' if llm_used else 'A deterministic fallback was used. ')
            + ('A saved template was used as style guidance. ' if request.template_draft else '')
            + f"Profile mode '{mode.get('name')}' was applied. The output was saved as a pending approval draft for human review."
        )

        draft_record = self.repository.create_draft(
            kind='recruiter_reply',
            title=f"Recruiter reply — {request.job_title or request.company or 'new conversation'}",
            input_payload=request.model_dump(),
            output_payload={
                'draft': draft,
                'rationale': rationale,
                'sources_used': [source.model_dump() for source in self._to_sources(chunks)],
                'evidence_map': evidence_map,
            },
        )

        return RecruiterReplyResponse(
            meta=self._meta(request.profile_mode),
            draft=draft,
            rationale=rationale,
            sources_used=self._to_sources(chunks),
            follow_up_questions=follow_up_questions,
            evidence_map=evidence_map,
            approval=ApprovalInfo(draft_id=draft_record['id'], status=draft_record['status']),
        )

    def generate_cover_letter(self, request: CoverLetterRequest) -> CoverLetterResponse:
        mode = self._resolve_profile_mode(request.profile_mode)
        chunks = self.retriever.search(
<<<<<<< HEAD
            query=f"{request.job_title} {request.company} {request.description} {request.profile_mode} {' '.join(mode.get('priority_skills', []))}",
=======
            query=f"{request.job_title} {request.company} {request.description} {request.profile_mode} {request.tone or ''} {request.motivation or ''} {request.key_points or ''} {' '.join(mode.get('priority_skills', []))}",
>>>>>>> origin/Custumize-Prompt_pages
            top_k=6,
        )
        evidence = []
        if any('uipath' in chunk.text.lower() or 'automation' in chunk.text.lower() for chunk in chunks):
            evidence.append('Relevant automation and UiPath delivery experience from CanAide and EPAM.')
        if any('ai' in chunk.text.lower() or 'machine learning' in chunk.text.lower() for chunk in chunks):
            evidence.append('Relevant AI/ML and agent-related learning and project context.')
        if any('requirements' in chunk.text.lower() or 'stakeholder' in chunk.text.lower() for chunk in chunks):
            evidence.append('Strong requirement translation and stakeholder collaboration background.')
        if any('lead' in chunk.label.lower() or 'team lead' in chunk.text.lower() for chunk in chunks):
            evidence.append('Leadership and review experience from team lead responsibilities.')
        evidence.extend(self._source_evidence(chunks))
        evidence = evidence[:6]

        draft = ''
        llm_used = False
        if self.llm and self.llm.is_enabled():
            system_prompt = (
                'You write short, punchy, personalised cover letters for Gustavo Monteiro. '
                'Use only the provided context and vacancy text. Do not invent facts. '
<<<<<<< HEAD
                'Keep it concise, natural, and relevant to the role. Return only the cover letter.'
=======
                'Keep it concise, natural, and relevant to the role. '
                'Reference at least one specific project, technology, or outcome from the retrieved context or the job posting. '
                'Return only the cover letter.'
>>>>>>> origin/Custumize-Prompt_pages
            )
            user_prompt = (
                f"Language: {request.language}\n"
                f"Profile mode: {mode.get('name')}\n"
                f"Profile mode focus: {mode.get('summary_focus')}\n"
                f"Priority skills: {', '.join(mode.get('priority_skills', []))}\n"
<<<<<<< HEAD
=======
                f"Tone preference: {request.tone or 'Auto'}\n"
                f"Motivation / fit note: {request.motivation or 'None'}\n"
                f"Key points to highlight: {request.key_points or 'None'}\n"
>>>>>>> origin/Custumize-Prompt_pages
                f"Company: {request.company}\n"
                f"Job title: {request.job_title}\n"
                f"Job description:\n{request.description}\n\n"
                f"Context about Gustavo:\n{self._context(chunks)}\n\n"
                f"Saved template guidance (use only as style/structure guidance, not as a source of facts):\n{self._template_hint(request.template_draft)}"
            )
            try:
                draft = self.llm.generate_text(system_prompt=system_prompt, user_prompt=user_prompt).text
                llm_used = True
            except Exception:
                draft = ''

        if not draft:
            template_greeting, template_closing = self._extract_template_parts(request.template_draft)
            default_closing = "Kind regards,\nGustavo Monteiro"
<<<<<<< HEAD
=======
            motivation_line = f" I am especially motivated by {request.motivation}." if request.motivation else ''
            key_points_line = f" Key points I want to highlight include: {request.key_points}." if request.key_points else ''
            tone_line = ''
            if request.tone:
                tone = request.tone.lower()
                if tone == 'direct and confident':
                    tone_line = ' I will keep this letter direct, clear, and confident while staying respectful.'
                elif tone == 'warm and conversational':
                    tone_line = ' I will keep the tone warm, conversational, and approachable.'
                elif tone == 'professional':
                    tone_line = ' I will keep the tone professional and concise.'

>>>>>>> origin/Custumize-Prompt_pages
            draft = (
                f"{template_greeting or 'Dear Hiring Team,'}\n\n"
                f"I am writing to express my interest in the {request.job_title} role at {request.company}. "
                f"My background combines software engineering, intelligent automation, and AI-related work, with hands-on experience across backend, mobile, RPA, and technical delivery. "
<<<<<<< HEAD
                f"I am particularly aligned with the {mode.get('headline') or request.profile_mode} angle for this role. "
=======
                f"I am particularly aligned with the {mode.get('headline') or request.profile_mode} angle for this role.{tone_line}{motivation_line}{key_points_line} "
>>>>>>> origin/Custumize-Prompt_pages
                f"I have worked on UiPath-based automation initiatives, stakeholder requirement analysis, technical documentation, and solution quality improvement, while also building broader skills in AI, machine learning, and data-oriented work. "
                f"What makes this opportunity especially appealing is the chance to contribute with a practical mindset, strong adaptability, and a profile that bridges engineering execution with automation and AI evolution.\n\n"
                f"Thank you for your consideration.\n\n"
                f"{template_closing or default_closing}"
            )

        rationale = (
            'Cover letter stays punchy, avoids unsupported claims, and emphasizes breadth across automation, software engineering, and AI. '
            + ('A retrieval-grounded LLM draft was used. ' if llm_used else 'A deterministic fallback was used. ')
            + ('A saved template was used as style guidance. ' if request.template_draft else '')
            + f"Profile mode '{mode.get('name')}' was applied. The output was saved as a pending approval draft for review."
        )
        missing_information = []
        if 'salary' not in request.description.lower() and 'compensation' not in request.description.lower():
            missing_information.append('Salary range not visible in the job description.')
        if 'hybrid' not in request.description.lower() and 'remote' not in request.description.lower() and 'onsite' not in request.description.lower():
            missing_information.append('Work model not explicit in the job description.')

        draft_record = self.repository.create_draft(
            kind='cover_letter',
            title=f"Cover letter — {request.company} / {request.job_title}",
            input_payload=request.model_dump(),
            output_payload={
                'draft': draft,
                'rationale': rationale,
                'sources_used': [source.model_dump() for source in self._to_sources(chunks)],
                'evidence_map': evidence,
                'missing_information': missing_information,
            },
        )

        return CoverLetterResponse(
            meta=self._meta(request.profile_mode),
            draft=draft,
            rationale=rationale,
            evidence_map=evidence,
            sources_used=self._to_sources(chunks),
            missing_information=missing_information,
            approval=ApprovalInfo(draft_id=draft_record['id'], status=draft_record['status']),
        )
