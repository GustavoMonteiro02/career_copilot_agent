from pydantic import BaseModel
from app.models.common import SourceItem, StandardResponseMeta


class StudyRequest(BaseModel):
    topic: str
    language: str = 'en'
    include_quiz: bool = False
    profile_mode: str = 'AI Engineer'


class StudyResponse(BaseModel):
    meta: StandardResponseMeta
    big_picture: str
    examples: list[str]
    theory: list[str]
    step_by_step: list[str]
    analogies: list[str]
    qa_scenarios: list[str]
    quiz: list[str] | None = None
    rationale: str
    sources_used: list[SourceItem]
