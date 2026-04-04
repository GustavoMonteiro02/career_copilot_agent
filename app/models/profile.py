from typing import Any
from pydantic import BaseModel


class ProfileResponse(BaseModel):
    profile_core: dict[str, Any]
    communication_rules: dict[str, Any]
    job_fit_preferences: dict[str, Any]
    learning_style: dict[str, Any]
    skills: dict[str, list[str]]
    education: list[dict[str, Any]]
    experiences: list[dict[str, Any]]
    projects: list[dict[str, Any]]
    certification_highlights: list[dict[str, Any]]
    profile_modes: list[dict[str, Any]] = []


class ProfileCustomizationRequest(BaseModel):
    profile_core: dict[str, Any] | None = None
    communication_rules: dict[str, Any] | None = None
    job_fit_preferences: dict[str, Any] | None = None
    learning_style: dict[str, Any] | None = None
    profile_modes: list[dict[str, Any]] | None = None
