from typing import Sequence
from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.job import JobProfile


class JobRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_job(self, job_data: dict) -> JobProfile:
        job = JobProfile(**job_data)
        self.session.add(job)
        await self.session.flush()
        return job

    async def get_job(self, job_id: str) -> JobProfile | None:
        result = await self.session.execute(
            select(JobProfile)
            .where(JobProfile.id == job_id, JobProfile.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()

    async def get_user_jobs(self, user_id: str) -> Sequence[JobProfile]:
        result = await self.session.execute(
            select(JobProfile)
            .where(JobProfile.user_id == user_id, JobProfile.deleted_at.is_(None))
            .order_by(desc(JobProfile.created_at))
        )
        return result.scalars().all()

    async def get_all_jobs(self, limit: int = 50, offset: int = 0) -> Sequence[JobProfile]:
        result = await self.session.execute(
            select(JobProfile)
            .where(JobProfile.deleted_at.is_(None), JobProfile.is_active.is_(True))
            .order_by(desc(JobProfile.created_at))
            .limit(limit)
            .offset(offset)
        )
        return result.scalars().all()

    async def count_all_jobs(self) -> int:
        result = await self.session.execute(
            select(func.count(JobProfile.id))
            .where(JobProfile.deleted_at.is_(None), JobProfile.is_active.is_(True))
        )
        return result.scalar() or 0

    async def update_job(self, job: JobProfile) -> JobProfile:
        await self.session.flush()
        return job

    async def soft_delete_job(self, job_id: str) -> bool:
        result = await self.session.execute(
            select(JobProfile).where(JobProfile.id == job_id, JobProfile.deleted_at.is_(None))
        )
        job = result.scalar_one_or_none()
        if job:
            from datetime import datetime, timezone
            job.deleted_at = datetime.now(timezone.utc)
            await self.session.flush()
            return True
        return False