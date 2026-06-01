from pydantic import BaseModel, Field

from app.models.common import ScoreComponent, SourceItem, StandardResponseMeta


class JobFitRequest(BaseModel):
    job_title: str
    company: str | None = None
    description: str = Field(min_length=20)
<<<<<<< HEAD
=======
    focus_area: str | None = None
    desired_outcome: str | None = None
>>>>>>> origin/Custumize-Prompt_pages
    language: str = 'en'
    profile_mode: str = 'Senior RPA Engineer'


class JobFitResponse(BaseModel):
    meta: StandardResponseMeta
    numeric_score: int
    rating: str
    recommended_action: str
    matched_strengths: list[str]
    matched_skills: list[str]
    gaps_or_open_questions: list[str]
    positive_signals: list[str]
    negative_signals: list[str]
    recruiter_angle: str
    rationale: str
    score_breakdown: list[ScoreComponent]
    matched_experiences: list[str]
    matched_projects: list[str]
    confidence: str
    sources_used: list[SourceItem]
