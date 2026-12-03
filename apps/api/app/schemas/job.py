from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime


# ── Request schemas ────────────────────────────────────────────────────────
class JobCreateRequest(BaseModel):
    company: str = Field(min_length=1, max_length=255)
    role_title: str = Field(min_length=1, max_length=255)
    location: Optional[str] = Field(default=None, max_length=255)
    employment_type: Optional[str] = Field(default=None, pattern=r"^(full-time|part-time|contract|internship)$")
    seniority: Optional[str] = Field(default=None, pattern=r"^(junior|mid|senior|lead|principal|executive)$")
    description_raw: Optional[str] = None
    source_url: Optional[HttpUrl] = None
    source_type: Optional[str] = Field(default=None, pattern=r"^(manual|linkedin|indeed|other)$")

    model_config = {"extra": "forbid"}


class JobUpdateRequest(BaseModel):
    company: Optional[str] = Field(default=None, min_length=1, max_length=255)
    role_title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    location: Optional[str] = Field(default=None, max_length=255)
    employment_type: Optional[str] = Field(default=None, pattern=r"^(full-time|part-time|contract|internship)$")
    seniority: Optional[str] = Field(default=None, pattern=r"^(junior|mid|senior|lead|principal|executive)$")
    description_raw: Optional[str] = None
    is_active: Optional[bool] = None

    model_config = {"extra": "forbid"}


# ── Response schemas ───────────────────────────────────────────────────────
class JobProfileResponse(BaseModel):
    id: str
    user_id: Optional[str]
    company: str
    role_title: str
    location: Optional[str]
    employment_type: Optional[str]
    seniority: Optional[str]
    description_raw: Optional[str]
    description_normalized: Optional[str]
    must_have_skills: List[dict] = []
    nice_to_have_skills: List[dict] = []
    responsibilities: List[str] = []
    qualifications: List[str] = []
    benefits: List[str] = []
    salary_min: Optional[int]
    salary_max: Optional[int]
    salary_currency: Optional[str]
    extraction_model: Optional[str]
    extraction_version: Optional[str]
    extracted_at: Optional[datetime]
    confidence_score: Optional[float]
    source_url: Optional[str]
    source_type: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class JobListResponse(BaseModel):
    jobs: List[JobProfileResponse]
    total: int
    page: int
    page_size: int