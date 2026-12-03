from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ── Request schemas ────────────────────────────────────────────────────────
class AnalysisCreateRequest(BaseModel):
    resume_id: str = Field(min_length=36, max_length=36)
    job_id: str = Field(min_length=36, max_length=36)

    model_config = {"extra": "forbid"}


# ── Response schemas ───────────────────────────────────────────────────────
class SkillMatchResponse(BaseModel):
    id: str
    job_skill_name: str
    candidate_skill_name: Optional[str]
    match_type: str
    evidence_strength: str
    lexical_score: Optional[float]
    semantic_score: Optional[float]
    structural_score: Optional[float]
    final_score: Optional[float]
    evidence_quotes: List[str] = []
    context: Optional[str]

    model_config = {"from_attributes": True}


class GapResultResponse(BaseModel):
    id: str
    job_skill_name: str
    gap_type: str
    severity: str
    required_level: Optional[str]
    candidate_level: Optional[str]
    years_gap: Optional[float]
    impact_score: Optional[float]
    recommendation_ids: List[str] = []
    context: Optional[str]

    model_config = {"from_attributes": True}


class RecommendationResponse(BaseModel):
    id: str
    gap_id: Optional[str]
    type: str
    priority: str
    title: str
    description: str
    rationale: str
    action_items: List[str] = []
    resources: List[dict] = []
    estimated_effort_hours: Optional[int]
    estimated_impact: Optional[float]
    confidence_score: Optional[float]

    model_config = {"from_attributes": True}


class AnalysisResponse(BaseModel):
    id: str
    resume_id: str
    job_id: str
    candidate_id: str
    skill_matches: List[SkillMatchResponse] = []
    gap_results: List[GapResultResponse] = []
    recommendations: List[RecommendationResponse] = []
    analysis_status: str
    error_details: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AnalysisListResponse(BaseModel):
    analyses: List[AnalysisResponse]
    total: int