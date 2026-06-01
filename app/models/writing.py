from pydantic import BaseModel, Field

from app.models.common import ApprovalInfo, SourceItem, StandardResponseMeta


class RecruiterReplyRequest(BaseModel):
    recruiter_message: str = Field(min_length=10)
    language: str = 'en'
    profile_mode: str = 'Senior RPA Engineer'
    company: str | None = None
    job_title: str | None = None
<<<<<<< HEAD
=======
    tone: str | None = None
    application_type: str | None = None
    key_points: str | None = None
>>>>>>> origin/Custumize-Prompt_pages
    template_draft: str | None = None


class RecruiterReplyResponse(BaseModel):
    meta: StandardResponseMeta
    draft: str
    rationale: str
    sources_used: list[SourceItem]
    follow_up_questions: list[str]
    evidence_map: list[str]
    approval: ApprovalInfo


class CoverLetterRequest(BaseModel):
    job_title: str
    company: str
    description: str = Field(min_length=20)
<<<<<<< HEAD
=======
    tone: str | None = None
    key_points: str | None = None
    motivation: str | None = None
>>>>>>> origin/Custumize-Prompt_pages
    language: str = 'en'
    profile_mode: str = 'Senior RPA Engineer'
    template_draft: str | None = None


class CoverLetterResponse(BaseModel):
    meta: StandardResponseMeta
    draft: str
    rationale: str
    evidence_map: list[str]
    sources_used: list[SourceItem]
    missing_information: list[str]
    approval: ApprovalInfo
