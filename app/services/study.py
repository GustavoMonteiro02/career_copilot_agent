from __future__ import annotations

from app.core.runtime_context import get_runtime_context
from app.models.common import SourceItem, StandardResponseMeta
from app.models.study import StudyRequest, StudyResponse
from app.services.llm import LLMService
from app.services.retrieval import KeywordRetriever


class StudyService:
    def __init__(self, profile: dict, retriever: KeywordRetriever, llm: LLMService | None = None) -> None:
        self.profile = profile
        self.retriever = retriever
        self.llm = llm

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

    def explain(self, request: StudyRequest) -> StudyResponse:
        chunks = self.retriever.search(query=request.topic, top_k=5)
        topic = request.topic.strip()
        llm_used = False
        runtime = get_runtime_context()
        meta = StandardResponseMeta(mode='study', profile_mode=request.profile_mode, trace_id=runtime.trace_id, llm_provider=self.llm.provider if self.llm and self.llm.is_enabled() else None, llm_model=self.llm.model if self.llm and self.llm.is_enabled() else None)

        if self.llm and self.llm.is_enabled():
            system_prompt = (
                "You are Gustavo's study assistant. "
                "Follow this order unless the topic strongly requires a different flow: big picture first, then examples, then theory, then step by step, then analogies, then Q&A scenarios. "
                "Use simple language, be accurate, and return valid JSON only with keys: "
                "big_picture, examples, theory, step_by_step, analogies, qa_scenarios, quiz. "
                "Each list key must contain a JSON array of strings. quiz may be an empty array."
            )
            user_prompt = (
                f"Language: {request.language}\n"
                f"Topic: {topic}\n"
                f"Include quiz: {request.include_quiz}\n\n"
                f"Context to use if relevant:\n{self._context(chunks)}"
            )
            try:
                payload = self.llm.generate_json(system_prompt=system_prompt, user_prompt=user_prompt)
                llm_used = True
                return StudyResponse(
                    meta=meta,
                    big_picture=payload.get('big_picture', ''),
                    examples=payload.get('examples', []),
                    theory=payload.get('theory', []),
                    step_by_step=payload.get('step_by_step', []),
                    analogies=payload.get('analogies', []),
                    qa_scenarios=payload.get('qa_scenarios', []),
                    quiz=payload.get('quiz', []) or None,
                    rationale='Study response followed the preferred teaching order using a retrieval-grounded LLM response.',
                    sources_used=self._to_sources(chunks),
                )
            except Exception:
                llm_used = False

        big_picture = f"{topic} can be studied as a practical engineering topic: first understand what problem it solves, then see concrete examples, then move into the core concepts and implementation steps."
        examples = [
            f"Example 1: relate {topic} to one of your own projects or automation workflows.",
            f"Example 2: compare a simple version of {topic} with a more production-style version.",
        ]
        theory = [
            f"Definition: explain what {topic} is and what it is not.",
            'Core components: inputs, process, outputs, constraints, and trade-offs.',
            'Engineering view: reliability, observability, evaluation, and maintainability.',
        ]
        step_by_step = [
            f"1. Define the problem you want {topic} to solve.",
            '2. Identify the minimum architecture or pipeline.',
            '3. Build a small example end to end.',
            '4. Evaluate the output quality and limitations.',
            '5. Improve with better retrieval, prompts, data, or orchestration.',
        ]
        analogies = [
            f"Think of {topic} like a workflow made of decisions, context, and actions instead of a single answer engine.",
            'Think of retrieval like giving the model the right notes before an exam instead of asking it to remember everything from memory.',
        ]
        qa_scenarios = [
            f"Q: What problem does {topic} solve? A: It depends on the use case, but usually it improves control, relevance, or automation quality.",
            f"Q: What usually goes wrong with {topic}? A: Weak data, vague goals, poor evaluation, and too much trust in generation without guardrails.",
        ]
        quiz = None
        if request.include_quiz:
            quiz = [
                f"Explain {topic} in your own words.",
                f"Give one real example where {topic} would help in a production system.",
                'What are the main trade-offs or risks?',
            ]
        rationale = 'Study response follows the preferred order: big picture, examples, theory, steps, analogies, then Q&A.' if not llm_used else 'Study response followed the preferred order using an LLM.'

        return StudyResponse(
            meta=meta,
            big_picture=big_picture,
            examples=examples,
            theory=theory,
            step_by_step=step_by_step,
            analogies=analogies,
            qa_scenarios=qa_scenarios,
            quiz=quiz,
            rationale=rationale,
            sources_used=self._to_sources(chunks),
        )
