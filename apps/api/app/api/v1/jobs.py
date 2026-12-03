from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.core.database import get_db
from app.core.security import get_current_user_id
from app.schemas.job import (
    JobCreateRequest,
    JobUpdateRequest,
    JobProfileResponse,
    JobListResponse,
)
from app.repositories.job_repo import JobRepository


router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("", response_model=JobProfileResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    body: JobCreateRequest,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    repo = JobRepository(db)
    job_data = body.model_dump()
    job_data["user_id"] = user_id
    job = await repo.create_job(job_data)
    return JobProfileResponse.model_validate(job)


@router.get("", response_model=JobListResponse)
async def list_jobs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    repo = JobRepository(db)
    offset = (page - 1) * page_size
    jobs = await repo.get_all_jobs(limit=page_size, offset=offset)
    total = await repo.count_all_jobs()
    return JobListResponse(
        jobs=[JobProfileResponse.model_validate(j) for j in jobs],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/my-jobs", response_model=JobListResponse)
async def list_my_jobs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    repo = JobRepository(db)
    offset = (page - 1) * page_size
    from app.models.job import JobProfile
    from sqlalchemy import select, desc
    result = await db.execute(
        select(JobProfile)
        .where(JobProfile.user_id == user_id, JobProfile.deleted_at.is_(None))
        .order_by(desc(JobProfile.created_at))
        .limit(page_size)
        .offset(offset)
    )
    jobs = result.scalars().all()
    total_result = await db.execute(
        select(select.func.count(JobProfile.id))
        .where(JobProfile.user_id == user_id, JobProfile.deleted_at.is_(None))
    )
    total = total_result.scalar() or 0
    return JobListResponse(
        jobs=[JobProfileResponse.model_validate(j) for j in jobs],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{job_id}", response_model=JobProfileResponse)
async def get_job(
    job_id: str,
    db: AsyncSession = Depends(get_db),
):
    repo = JobRepository(db)
    job = await repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobProfileResponse.model_validate(job)


@router.patch("/{job_id}", response_model=JobProfileResponse)
async def update_job(
    job_id: str,
    body: JobUpdateRequest,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    repo = JobRepository(db)
    job = await repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to update this job")

    update_data = body.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(job, key, value)

    updated_job = await repo.update_job(job)
    return JobProfileResponse.model_validate(updated_job)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_job(
    job_id: str,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    repo = JobRepository(db)
    job = await repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this job")

    success = await repo.soft_delete_job(job_id)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete job")