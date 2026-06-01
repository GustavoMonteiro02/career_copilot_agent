from __future__ import annotations

import re
from dataclasses import dataclass

from app.models.common import ScoreComponent


@dataclass
class JobFitScoreBreakdown:
    numeric_score: int
    rating: str
    matched_skills: list[str]
    matched_strengths: list[str]
    positive_signals: list[str]
    negative_signals: list[str]
    gaps_or_open_questions: list[str]
    recommended_action: str
    recruiter_angle: str
    rationale: str
    score_breakdown: list[ScoreComponent]
    matched_experiences: list[str]
    matched_projects: list[str]
    confidence: str


class JobFitScoringService:
    def __init__(self, profile: dict) -> None:
        self.profile = profile
        self.all_skills = sorted({skill for values in profile['skills'].values() for skill in values}, key=str.lower)
        self.weights = profile.get('job_fit_preferences', {}).get('weights', {})
        self.profile_modes = profile.get('profile_modes', [])

    @staticmethod
    def _contains_any(text: str, keywords: list[str]) -> list[str]:
        lowered = text.lower()
        return [kw for kw in keywords if kw.lower() in lowered]

    @staticmethod
    def _tokenize(text: str) -> set[str]:
        return {token for token in re.findall(r'[a-zA-Z0-9+#.-]+', text.lower()) if len(token) > 2}

    def _match_profile_items(self, text: str, items: list[dict], *, title_key: str = 'title', summary_key: str = 'summary') -> list[str]:
        text_tokens = self._tokenize(text)
        ranked: list[tuple[int, str]] = []
        for item in items:
            title = item.get(title_key, '')
            summary = item.get(summary_key, '')
            haystack = ' '.join([title, summary, ' '.join(item.get('highlights', [])), ' '.join(item.get('tags', []))])
            overlap = len(text_tokens & self._tokenize(haystack))
            if overlap:
                label = f"{item.get('company', '')} — {title}".strip(' —') if item.get('company') else title
                ranked.append((overlap, label))
        ranked.sort(key=lambda row: row[0], reverse=True)
        return [label for _, label in ranked[:4]]

    def _resolve_profile_mode(self, profile_mode: str) -> dict:
        for mode in self.profile_modes:
            if profile_mode in {mode.get('key'), mode.get('name')}:
                return mode
        return {'key': profile_mode, 'name': profile_mode, 'headline': profile_mode, 'summary_focus': '', 'priority_skills': []}

<<<<<<< HEAD
    def analyze(self, job_title: str, description: str, profile_mode: str) -> JobFitScoreBreakdown:
        mode = self._resolve_profile_mode(profile_mode)
        text = f"{job_title} {description} {' '.join(mode.get('priority_skills', []))}".lower()
=======
    def analyze(self, job_title: str, description: str, profile_mode: str, focus_area: str | None = None, desired_outcome: str | None = None) -> JobFitScoreBreakdown:
        mode = self._resolve_profile_mode(profile_mode)
        extra_context = ' '.join([focus_area or '', desired_outcome or '']).strip()
        text = f"{job_title} {description} {extra_context} {' '.join(mode.get('priority_skills', []))}".lower()
>>>>>>> origin/Custumize-Prompt_pages
        matched_skills = [skill for skill in self.all_skills if skill.lower() in text]

        role_hits = self._contains_any(text, ['rpa', 'automation', 'uipath', 'ai engineer', 'machine learning', 'llm', 'python', 'agent'])
        seniority_hits = self._contains_any(text, ['senior', 'lead', 'owner', 'architect', 'mentor', 'principal'])
        culture_hits = self._contains_any(text, ['transparent', 'collaborative', 'respect', 'empathy', 'organized', 'culture', 'growth', 'supportive'])
        salary_hits = self._contains_any(text, ['salary', 'compensation', 'package', 'benefits', 'gross'])
        growth_hits = self._contains_any(text, ['growth', 'career progression', 'ownership', 'impact', 'leadership', 'mentoring'])
        remote_hits = self._contains_any(text, ['remote', 'hybrid', 'onsite'])
        negative_hits = self._contains_any(text, ['under pressure', 'chaotic', 'disorganized', 'weekend', 'always on', 'micromanage', 'fast-paced under pressure'])

        role_max = int(self.weights.get('role_and_technology_alignment', 30))
        seniority_max = int(self.weights.get('seniority_alignment', 15))
        culture_max = int(self.weights.get('culture_and_organization', 20))
        work_model_max = int(self.weights.get('work_model_and_location', 10))
        salary_max = int(self.weights.get('salary_transparency', 10))
        growth_max = int(self.weights.get('growth_potential', 10))
        penalty_max = int(self.weights.get('red_flags_penalty', 5))

        role_score = min(role_max, 10 + len(role_hits) * 4 + min(len(matched_skills), 8) * 2)
        seniority_score = min(seniority_max, 4 + len(seniority_hits) * 3)
        culture_score = min(culture_max, len(culture_hits) * 4)
        work_model_score = work_model_max if remote_hits else max(work_model_max - 2, 0)
        salary_score = salary_max if salary_hits else max(salary_max - 5, 0)
        growth_score = min(growth_max, 2 + len(growth_hits) * 2)
        penalty = min(penalty_max, len(negative_hits) * 2)

        score_breakdown = [
            ScoreComponent(label='Role and technology alignment', score=role_score, max_score=role_max, notes=role_hits[:6] or matched_skills[:6]),
            ScoreComponent(label='Seniority alignment', score=seniority_score, max_score=seniority_max, notes=seniority_hits[:4]),
            ScoreComponent(label='Culture and organization', score=culture_score, max_score=culture_max, notes=culture_hits[:5]),
            ScoreComponent(label='Work model clarity', score=work_model_score, max_score=work_model_max, notes=remote_hits[:3] or ['Flexible by default, but work model is still worth confirming.']),
            ScoreComponent(label='Salary transparency', score=salary_score, max_score=salary_max, notes=salary_hits[:4] or ['Salary range not explicit.']),
            ScoreComponent(label='Growth potential', score=growth_score, max_score=growth_max, notes=growth_hits[:4]),
            ScoreComponent(label='Red flag penalty', score=penalty, max_score=penalty_max, notes=negative_hits[:4]),
        ]

        numeric_score = max(0, min(100, sum(item.score for item in score_breakdown[:-1]) - penalty))
        if numeric_score >= 78:
            rating = 'green'
            recommended_action = 'Strong fit. Prioritize this role and reply quickly.'
        elif numeric_score >= 58:
            rating = 'yellow'
            recommended_action = 'Potential fit. Clarify salary, scope, and team maturity before investing more time.'
        else:
            rating = 'red'
            recommended_action = 'Weak fit from the current signals. Clarify major gaps before proceeding.'

        matched_strengths = []
        if any(word in text for word in ['uipath', 'automation', 'rpa']):
            matched_strengths.append('Strong RPA and automation background with UiPath delivery experience.')
        if any(word in text for word in ['ai', 'llm', 'machine learning', 'agents']):
            matched_strengths.append('Relevant AI and agent engineering foundation supported by projects, certifications, and current study.')
        if any(word in text for word in ['stakeholder', 'requirements', 'business', 'client']):
            matched_strengths.append('Experience translating business and stakeholder requirements into implementation tasks.')
        if any(word in text for word in ['lead', 'mentor', 'review', 'team']):
            matched_strengths.append('Leadership, mentoring, and review experience from team lead responsibilities.')

        gaps_or_open_questions = []
        if not salary_hits:
            gaps_or_open_questions.append('Salary range is not explicit.')
        if not remote_hits:
            gaps_or_open_questions.append('Work model is not explicit.')
        if 'uipath' not in text and 'rpa' not in text and 'ai' in profile_mode.lower():
            gaps_or_open_questions.append('Need to confirm how hands-on the AI engineering scope really is.')
        if 'english' not in text and 'portuguese' not in text and 'german' not in text and 'spanish' not in text:
            gaps_or_open_questions.append('Language expectations are not explicit.')

        matched_experiences = self._match_profile_items(text, self.profile.get('experiences', []))
        matched_projects = self._match_profile_items(text, self.profile.get('projects', []))

<<<<<<< HEAD
=======
        matched_context: list[str] = []
        if matched_experiences:
            matched_context.append(f"experience in {', '.join(matched_experiences[:2])}")
        if matched_projects:
            matched_context.append(f"projects like {', '.join(matched_projects[:2])}")
        context_summary = '; '.join(matched_context) if matched_context else 'no highly specific experience or project matches were found yet'

>>>>>>> origin/Custumize-Prompt_pages
        evidence_points = len(matched_skills[:8]) + len(matched_experiences) + len(matched_projects)
        confidence = 'high' if evidence_points >= 8 else 'medium' if evidence_points >= 4 else 'low'

        recruiter_angle = (
<<<<<<< HEAD
            f"Position the profile around {mode.get('headline') or mode.get('name')} and practical delivery across automation, AI, and software engineering breadth, "
            'then ask for salary range, delivery expectations, and team maturity details.'
        )
        rationale = (
            f'Score reflects weighted alignment across role and technology, seniority, culture, work model clarity, salary transparency, and growth potential, '
            f'with penalties for red flags. Confidence is {confidence} because the match evidence currently includes {len(matched_skills)} direct skill hits, '
            f'{len(matched_experiences)} relevant experience matches, and {len(matched_projects)} project matches.'
=======
            f"Position the profile around {mode.get('headline') or mode.get('name')} with practical delivery across automation, AI, and software engineering breadth. "
            f"Highlight {context_summary}. Then ask for salary range, delivery expectations, and team maturity details."
        )
        rationale = (
            f'Score reflects weighted alignment across role and technology, seniority, culture, work model clarity, salary transparency, and growth potential, '
            f'with penalties for red flags. Confidence is {confidence} because the match evidence includes {len(matched_skills)} direct skill hits, '
            f'{len(matched_experiences)} relevant experience matches, and {len(matched_projects)} project matches. '
            f'{"Top matches: " + context_summary + "." if matched_context else "No highly specific experience or project matches were found, so the recommendation stays conservative."}'
>>>>>>> origin/Custumize-Prompt_pages
        )

        return JobFitScoreBreakdown(
            numeric_score=numeric_score,
            rating=rating,
            matched_skills=matched_skills[:12],
            matched_strengths=matched_strengths or ['Broad software, automation, and AI profile with continuous learning.'],
            positive_signals=sorted(set(culture_hits + growth_hits + salary_hits + remote_hits)),
            negative_signals=negative_hits,
            gaps_or_open_questions=gaps_or_open_questions,
            recommended_action=recommended_action,
            recruiter_angle=recruiter_angle,
            rationale=rationale,
            score_breakdown=score_breakdown,
            matched_experiences=matched_experiences,
            matched_projects=matched_projects,
            confidence=confidence,
        )
