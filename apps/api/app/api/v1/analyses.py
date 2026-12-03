from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user_id
from app.schemas.analysis import (
    AnalysisCreateRequest,
    AnalysisResponse,
    AnalysisListResponse,
)
from app.repositories.resume_repo import ResumeRepository
from app.repositories.job_repo import JobRepository
from app.repositories.analysis_repo import AnalysisRepository


router = APIRouter(prefix="/analyses", tags=["analyses"])


@router.post("", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def create_analysis(
    body: AnalysisCreateRequest,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    # Verify resume belongs to user
    resume_repo = ResumeRepository(db)
    resume = await resume_repo.get_resume(body.resume_id)
    if not resume or resume.user_id != user_id:
        raise HTTPException(status_code=404, detail="Resume not found")

    # Verify job exists
    job_repo = JobRepository(db)
    job = await job_repo.get_job(body.job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Get latest resume version
    latest_version = await resume_repo.get_latest_version(body.resume_id)
    if not latest_version:
        raise HTTPException(status_code=400, detail="Resume has no versions")

    # Get or create candidate profile
    candidate_profile = await resume_repo.get_candidate_profile(latest_version.id)
    if not candidate_profile:
        candidate_profile = await resume_repo.create_candidate_profile(latest_version.id)

    # Create analysis
    analysis_repo = AnalysisRepository(db)
    analysis = await analysis_repo.create_analysis(
        resume_id=body.resume_id,
        job_id=body.job_id,
        candidate_id=candidate_profile.id,
    )

    # TODO: Trigger Celery task to run analysis
    # from app.workers.analysis_tasks import run_analysis_task
    # run_analysis_task.delay(analysis.id)

    return AnalysisResponse.model_validate(analysis)


@router.get("", response_model=AnalysisListResponse)
async def list_analyses(
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    repo = AnalysisRepository(db)
    analyses = await repo.get_user_analyses(user_id)
    return AnalysisListResponse(
        analyses=[AnalysisResponse.model_validate(a) for a in analyses],
        total=len(analyses),
    )


@router.get("/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(
    analysis_id: str,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    repo = AnalysisRepository(db)
    analysis = await repo.get_analysis_with_results(analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    # Verify ownership through resume
    if analysis.resume.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to view this analysis")

    return AnalysisResponse.model_validate(analysis)