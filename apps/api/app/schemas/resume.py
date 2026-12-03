from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime


# ── Request schemas ────────────────────────────────────────────────────────
class ResumeCreateRequest(BaseModel):
    display_name: Optional[str] = Field(default=None, max_length=255)

    model_config = {"extra": "forbid"}


class ResumeVersionCreateRequest(BaseModel):
    file_key: str = Field(min_length=1, max_length=500)
    file_type: str = Field(pattern=r"^(pdf|docx|txt)$")
    file_size_bytes: int = Field(gt=0, le=50_000_000)  # Max 50MB

    model_config = {"extra": "forbid"}


# ── Response schemas ───────────────────────────────────────────────────────
class ResumeVersionResponse(BaseModel):
    id: str
    resume_id: str
    version_number: int
    file_key: Optional[str]
    file_type: Optional[str]
    file_size_bytes: Optional[int]
    parse_status: str
    parse_error: Optional[str]
    uploaded_at: datetime

    model_config = {"from_attributes": True}


class ResumeResponse(BaseModel):
    id: str
    user_id: str
    display_name: Optional[str]
    created_at: datetime
    versions: List[ResumeVersionResponse] = []

    model_config = {"from_attributes": True}


class ResumeListResponse(BaseModel):
    resumes: List[ResumeResponse]
    total: int


class UploadUrlResponse(BaseModel):
    upload_url: str
    object_key: str
    expires_in: int