from pydantic import BaseModel


class FeedbackRequest(BaseModel):
    workflow: str
    category: str
    target_type: str = 'result'
    target_id: str | None = None
    profile_mode: str | None = None
    notes: str | None = None
    source_labels: list[str] = []


class FeedbackResponse(BaseModel):
    feedback_id: str
    status: str = 'recorded'
