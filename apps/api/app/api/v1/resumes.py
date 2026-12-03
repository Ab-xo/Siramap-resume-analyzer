from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user_id
from app.schemas.resume import (
    ResumeCreateRequest,
    ResumeVersionCreateRequest,
    ResumeResponse,
    ResumeListResponse,
    ResumeVersionResponse,
    UploadUrlResponse,
)
from app.repositories.resume_repo import ResumeRepository
from app.services.storage_service import storage_service


router = APIRouter(prefix="/resumes", tags=["resumes"])


@router.post("", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
async def create_resume(
    body: ResumeCreateRequest,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    repo = ResumeRepository(db)
    resume = await repo.create_resume(user_id, body.display_name)
    return ResumeResponse.model_validate(resume)


@router.get("", response_model=ResumeListResponse)
async def list_resumes(
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    repo = ResumeRepository(db)
    resumes = await repo.get_user_resumes(user_id)
    return ResumeListResponse(
        resumes=[ResumeResponse.model_validate(r) for r in resumes],
        total=len(resumes),
    )


@router.get("/{resume_id}", response_model=ResumeResponse)
async def get_resume(
    resume_id: str,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    repo = ResumeRepository(db)
    resume = await repo.get_resume(resume_id)
    if not resume or resume.user_id != user_id:
        raise HTTPException(status_code=404, detail="Resume not found")
    return ResumeResponse.model_validate(resume)


@router.post("/{resume_id}/versions", response_model=ResumeVersionResponse, status_code=status.HTTP_201_CREATED)
async def create_resume_version(
    resume_id: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    repo = ResumeRepository(db)
    resume = await repo.get_resume(resume_id)
    if not resume or resume.user_id != user_id:
        raise HTTPException(status_code=404, detail="Resume not found")

    # Get next version number
    latest = await repo.get_latest_version(resume_id)
    version_number = (latest.version_number + 1) if latest else 1

    # Upload file to MinIO
    file_content = await file.read()
    file_type = file.content_type or "application/octet-stream"
    ext_map = {
        "application/pdf": "pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
        "text/plain": "txt",
    }
    file_ext = ext_map.get(file_type, "pdf")
    object_key = f"users/{user_id}/resumes/{resume_id}/v{version_number}.{file_ext}"
    storage_service.upload_file(file_content, object_key, file_type)

    version = await repo.create_version(
        resume_id=resume_id,
        version_number=version_number,
        file_key=object_key,
        file_type=file_ext,
        file_size_bytes=len(file_content),
    )

    # TODO: Trigger Celery task to parse resume
    # from app.workers.parse_tasks import parse_resume_task
    # parse_resume_task.delay(version.id)

    return ResumeVersionResponse.model_validate(version)


@router.post("/{resume_id}/versions/presigned", response_model=UploadUrlResponse)
async def get_presigned_upload_url(
    resume_id: str,
    body: ResumeVersionCreateRequest,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    repo = ResumeRepository(db)
    resume = await repo.get_resume(resume_id)
    if not resume or resume.user_id != user_id:
        raise HTTPException(status_code=404, detail="Resume not found")

    latest = await repo.get_latest_version(resume_id)
    version_number = (latest.version_number + 1) if latest else 1

    object_key = f"users/{user_id}/resumes/{resume_id}/v{version_number}.{body.file_type}"
    upload_url = storage_service.get_presigned_url(object_key, expires=3600)

    return UploadUrlResponse(
        upload_url=upload_url,
        object_key=object_key,
        expires_in=3600,
    )


@router.get("/{resume_id}/versions", response_model=List[ResumeVersionResponse])
async def list_resume_versions(
    resume_id: str,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    repo = ResumeRepository(db)
    resume = await repo.get_resume(resume_id)
    if not resume or resume.user_id != user_id:
        raise HTTPException(status_code=404, detail="Resume not found")

    # Get all versions for this resume
    from sqlalchemy import select, desc
    from app.models.resume import ResumeVersion
    result = await db.execute(
        select(ResumeVersion)
        .where(ResumeVersion.resume_id == resume_id, ResumeVersion.deleted_at.is_(None))
        .order_by(desc(ResumeVersion.version_number))
    )
    versions = result.scalars().all()
    return [ResumeVersionResponse.model_validate(v) for v in versions]


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resume(
    resume_id: str,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    repo = ResumeRepository(db)
    resume = await repo.get_resume(resume_id)
    if not resume or resume.user_id != user_id:
        raise HTTPException(status_code=404, detail="Resume not found")

    success = await repo.soft_delete_resume(resume_id)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete resume")