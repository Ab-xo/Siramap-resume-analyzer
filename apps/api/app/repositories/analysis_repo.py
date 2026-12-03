from typing import Sequence
from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.analysis import Analysis
from app.models.skill_match import SkillMatch
from app.models.gap_result import GapResult
from app.models.recommendation import Recommendation


class AnalysisRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_analysis(
        self,
        resume_id: str,
        job_id: str,
        candidate_id: str,
    ) -> Analysis:
        analysis = Analysis(
            resume_id=resume_id,
            job_id=job_id,
            candidate_id=candidate_id,
            analysis_status="pending",
        )
        self.session.add(analysis)
        await self.session.flush()
        return analysis

    async def get_analysis(self, analysis_id: str) -> Analysis | None:
        result = await self.session.execute(
            select(Analysis)
            .where(Analysis.id == analysis_id, Analysis.deleted_at.is_(None))
            .options(
                selectinload(Analysis.skill_matches),
                selectinload(Analysis.gap_results),
                selectinload(Analysis.recommendations),
            )
        )
        return result.scalar_one_or_none()

    async def get_user_analyses(self, user_id: str) -> Sequence[Analysis]:
        result = await self.session.execute(
            select(Analysis)
            .join(Analysis.resume)
            .where(Analysis.resume.has(user_id=user_id), Analysis.deleted_at.is_(None))
            .order_by(desc(Analysis.created_at))
        )
        return result.scalars().all()

    async def update_analysis(self, analysis: Analysis) -> Analysis:
        await self.session.flush()
        return analysis

    async def set_analysis_status(
        self,
        analysis_id: str,
        status: str,
        error_details: str | None = None,
    ) -> Analysis | None:
        result = await self.session.execute(
            select(Analysis).where(Analysis.id == analysis_id, Analysis.deleted_at.is_(None))
        )
        analysis = result.scalar_one_or_none()
        if analysis:
            analysis.analysis_status = status
            if error_details:
                analysis.error_details = error_details
            await self.session.flush()
        return analysis

    async def add_skill_matches(
        self,
        analysis_id: str,
        skill_matches: list[dict],
    ) -> list[SkillMatch]:
        matches = []
        for match_data in skill_matches:
            match = SkillMatch(analysis_id=analysis_id, **match_data)
            self.session.add(match)
            matches.append(match)
        await self.session.flush()
        return matches

    async def add_gap_results(
        self,
        analysis_id: str,
        gap_results: list[dict],
    ) -> list[GapResult]:
        gaps = []
        for gap_data in gap_results:
            gap = GapResult(analysis_id=analysis_id, **gap_data)
            self.session.add(gap)
            gaps.append(gap)
        await self.session.flush()
        return gaps

    async def add_recommendations(
        self,
        analysis_id: str,
        recommendations: list[dict],
    ) -> list[Recommendation]:
        recs = []
        for rec_data in recommendations:
            rec = Recommendation(analysis_id=analysis_id, **rec_data)
            self.session.add(rec)
            recs.append(rec)
        await self.session.flush()
        return recs

    async def get_analysis_with_results(self, analysis_id: str) -> Analysis | None:
        result = await self.session.execute(
            select(Analysis)
            .where(Analysis.id == analysis_id, Analysis.deleted_at.is_(None))
            .options(
                selectinload(Analysis.skill_matches),
                selectinload(Analysis.gap_results).selectinload(GapResult.recommendations),
                selectinload(Analysis.recommendations),
            )
        )
        return result.scalar_one_or_none()