from typing import Sequence
from uuid import UUID
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.resume import Resume, ResumeVersion
from app.models.candidate import CandidateProfile


class ResumeRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_resume(self, user_id: str, display_name: str | None = None) -> Resume:
        resume = Resume(user_id=user_id, display_name=display_name)
        self.session.add(resume)
        await self.session.flush()
        return resume

    async def get_resume(self, resume_id: str) -> Resume | None:
        result = await self.session.execute(
            select(Resume)
            .where(Resume.id == resume_id, Resume.deleted_at.is_(None))
            .options(selectinload(Resume.versions))
        )
        return result.scalar_one_or_none()

    async def get_user_resumes(self, user_id: str) -> Sequence[Resume]:
        result = await self.session.execute(
            select(Resume)
            .where(Resume.user_id == user_id, Resume.deleted_at.is_(None))
            .order_by(desc(Resume.created_at))
        )
        return result.scalars().all()

    async def update_resume(self, resume: Resume) -> Resume:
        await self.session.flush()
        return resume

    async def soft_delete_resume(self, resume_id: str) -> bool:
        result = await self.session.execute(
            select(Resume).where(Resume.id == resume_id, Resume.deleted_at.is_(None))
        )
        resume = result.scalar_one_or_none()
        if resume:
            from datetime import datetime, timezone
            resume.deleted_at = datetime.now(timezone.utc)
            await self.session.flush()
            return True
        return False

    async def create_version(
        self,
        resume_id: str,
        version_number: int,
        file_key: str | None = None,
        file_type: str | None = None,
        file_size_bytes: int | None = None,
    ) -> ResumeVersion:
        version = ResumeVersion(
            resume_id=resume_id,
            version_number=version_number,
            file_key=file_key,
            file_type=file_type,
            file_size_bytes=file_size_bytes,
        )
        self.session.add(version)
        await self.session.flush()
        return version

    async def get_version(self, version_id: str) -> ResumeVersion | None:
        result = await self.session.execute(
            select(ResumeVersion)
            .where(ResumeVersion.id == version_id, ResumeVersion.deleted_at.is_(None))
            .options(
                selectinload(ResumeVersion.candidate_profile),
                selectinload(ResumeVersion.embeddings),
            )
        )
        return result.scalar_one_or_none()

    async def get_latest_version(self, resume_id: str) -> ResumeVersion | None:
        result = await self.session.execute(
            select(ResumeVersion)
            .where(ResumeVersion.resume_id == resume_id, ResumeVersion.deleted_at.is_(None))
            .order_by(desc(ResumeVersion.version_number))
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def update_version(self, version: ResumeVersion) -> ResumeVersion:
        await self.session.flush()
        return version

    async def set_version_raw_text(
        self, version_id: str, raw_text: str, parse_status: str
    ) -> ResumeVersion | None:
        version = await self.get_version(version_id)
        if version:
            version.raw_text = raw_text
            version.parse_status = parse_status
            await self.session.flush()
        return version

    async def set_version_parse_error(self, version_id: str, error: str) -> ResumeVersion | None:
        version = await self.get_version(version_id)
        if version:
            version.parse_status = "failed"
            version.parse_error = error
            await self.session.flush()
        return version

    async def get_user_resume_versions(self, user_id: str) -> Sequence[ResumeVersion]:
        result = await self.session.execute(
            select(ResumeVersion)
            .join(Resume, Resume.id == ResumeVersion.resume_id)
            .where(Resume.user_id == user_id, ResumeVersion.deleted_at.is_(None))
            .order_by(desc(ResumeVersion.uploaded_at))
        )
        return result.scalars().all()

    async def create_candidate_profile(self, resume_version_id: str) -> CandidateProfile:
        from app.models.candidate import CandidateProfile
        profile = CandidateProfile(resume_version_id=resume_version_id)
        self.session.add(profile)
        await self.session.flush()
        return profile

    async def get_candidate_profile(self, resume_version_id: str) -> CandidateProfile | None:
        result = await self.session.execute(
            select(CandidateProfile)
            .where(CandidateProfile.resume_version_id == resume_version_id, CandidateProfile.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()

    async def update_candidate_profile(self, profile: CandidateProfile) -> CandidateProfile:
        await self.session.flush()
        return profile