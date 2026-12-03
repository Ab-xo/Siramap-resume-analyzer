from celery import shared_task
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
import asyncio
import logging
import json

from app.config import get_settings
from app.models.analysis import Analysis
from app.models.job import JobProfile
from app.models.candidate import CandidateProfile
from app.models.skill_match import SkillMatch
from app.models.gap_result import GapResult
from app.models.recommendation import Recommendation

settings = get_settings()
logger = logging.getLogger(__name__)

engine = create_async_engine(settings.database_url, pool_pre_ping=True)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def run_analysis_task(self, analysis_id: str):
    """Run full analysis pipeline: skill matching, gap analysis, recommendations."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(_run_analysis_async(analysis_id))
    except Exception as e:
        logger.error(f"Analysis task failed for analysis {analysis_id}: {e}")
        raise self.retry(exc=e)
    finally:
        loop.close()


async def _run_analysis_async(analysis_id: str):
    async with AsyncSessionLocal() as session:
        # Get analysis
        result = await session.execute(
            select(Analysis).where(Analysis.id == analysis_id)
        )
        analysis = result.scalar_one_or_none()
        if not analysis:
            raise ValueError(f"Analysis {analysis_id} not found")

        # Update status to processing
        analysis.analysis_status = "processing"
        await session.flush()

        try:
            # Get related data
            job_result = await session.execute(
                select(JobProfile).where(JobProfile.id == analysis.job_id)
            )
            job = job_result.scalar_one_or_none()

            candidate_result = await session.execute(
                select(CandidateProfile).where(CandidateProfile.id == analysis.candidate_id)
            )
            candidate = candidate_result.scalar_one_or_none()

            if not job or not candidate:
                raise ValueError("Job or candidate profile not found")

            # Run matching pipeline (stubbed for Phase 1 - Phase 2 implements real LLM extraction)
            skill_matches = _compute_skill_matches(job, candidate)
            gap_results = _compute_gap_analysis(job, candidate, skill_matches)
            recommendations = _generate_recommendations(job, candidate, gap_results)

            # Persist results
            for match_data in skill_matches:
                match = SkillMatch(analysis_id=analysis_id, **match_data)
                session.add(match)

            gap_ids = []
            for gap_data in gap_results:
                gap = GapResult(analysis_id=analysis_id, **gap_data)
                session.add(gap)
                await session.flush()
                gap_ids.append(gap.id)

            # Link recommendations to gaps
            for i, rec_data in enumerate(recommendations):
                if i < len(gap_ids):
                    rec_data["gap_id"] = gap_ids[i]
                rec = Recommendation(analysis_id=analysis_id, **rec_data)
                session.add(rec)

            # Update analysis with summary
            analysis.skill_matches = [m["job_skill_name"] for m in skill_matches]
            analysis.gap_results = [g["job_skill_name"] for g in gap_results]
            analysis.recommendations = [r["title"] for r in recommendations]
            analysis.analysis_status = "completed"
            await session.commit()

            logger.info(f"Successfully completed analysis {analysis_id}")

        except Exception as e:
            analysis.analysis_status = "failed"
            analysis.error_details = str(e)
            await session.commit()
            logger.error(f"Failed to run analysis {analysis_id}: {e}")
            raise


def _compute_skill_matches(job: JobProfile, candidate: CandidateProfile) -> list[dict]:
    """Stub: Compute skill matches between job requirements and candidate skills."""
    matches = []

    # Get all job skills (must-have + nice-to-have)
    job_skills = job.must_have_skills + job.nice_to_have_skills
    candidate_skills = candidate.skills

    # Simple string matching for Phase 1
    candidate_skill_names = [s.get("name", "").lower() for s in candidate_skills if isinstance(s, dict)]

    for job_skill in job_skills:
        if not isinstance(job_skill, dict):
            continue
        job_skill_name = job_skill.get("name", "")
        job_skill_lower = job_skill_name.lower()

        # Find best match
        best_match = None
        best_score = 0.0

        for cand_skill in candidate_skills:
            if not isinstance(cand_skill, dict):
                continue
            cand_skill_name = cand_skill.get("name", "")
            cand_skill_lower = cand_skill_name.lower()

            # Simple lexical similarity
            if job_skill_lower == cand_skill_lower:
                score = 1.0
                match_type = "direct"
            elif job_skill_lower in cand_skill_lower or cand_skill_lower in job_skill_lower:
                score = 0.8
                match_type = "transferable"
            elif any(word in cand_skill_lower for word in job_skill_lower.split()):
                score = 0.5
                match_type = "adjacent"
            else:
                score = 0.0
                match_type = "missing"

            if score > best_score:
                best_score = score
                best_match = cand_skill_name

        if best_score >= 0.5:
            matches.append({
                "job_skill_name": job_skill_name,
                "candidate_skill_name": best_match,
                "match_type": match_type,
                "evidence_strength": "strong" if best_score >= 0.8 else "moderate",
                "lexical_score": round(best_score, 3),
                "semantic_score": round(best_score * 0.9, 3),
                "structural_score": round(best_score * 0.8, 3),
                "final_score": round(best_score, 3),
                "evidence_quotes": [f"Found '{best_match}' in candidate profile"],
                "context": f"Matched via {match_type} matching",
            })
        else:
            matches.append({
                "job_skill_name": job_skill_name,
                "candidate_skill_name": None,
                "match_type": "missing",
                "evidence_strength": "inferred",
                "lexical_score": 0.0,
                "semantic_score": 0.0,
                "structural_score": 0.0,
                "final_score": 0.0,
                "evidence_quotes": [],
                "context": "No matching skill found in candidate profile",
            })

    return matches


def _compute_gap_analysis(
    job: JobProfile,
    candidate: CandidateProfile,
    skill_matches: list[dict],
) -> list[dict]:
    """Stub: Compute gaps between job requirements and candidate profile."""
    gaps = []

    for match in skill_matches:
        if match["match_type"] == "missing":
            # Determine severity based on must-have vs nice-to-have
            job_skill_name = match["job_skill_name"]
            is_must_have = any(
                s.get("name") == job_skill_name for s in job.must_have_skills if isinstance(s, dict)
            )

            gaps.append({
                "job_skill_name": job_skill_name,
                "gap_type": "missing",
                "severity": "critical" if is_must_have else "major",
                "required_level": "proficient",
                "candidate_level": "none",
                "years_gap": 2.0 if is_must_have else 1.0,
                "impact_score": 0.9 if is_must_have else 0.6,
                "recommendation_ids": [],
                "context": f"Required skill '{job_skill_name}' not found in candidate profile",
            })
        elif match["match_type"] in ("transferable", "adjacent") and match["final_score", 0] < 0.7:
            gaps.append({
                "job_skill_name": match["job_skill_name"],
                "gap_type": "weak",
                "severity": "major" if match["final_score", 0] < 0.5 else "minor",
                "required_level": "proficient",
                "candidate_level": "developing",
                "years_gap": 1.0,
                "impact_score": 0.7,
                "recommendation_ids": [],
                "context": f"Candidate has related skill '{match['candidate_skill_name']}' but not at required level",
            })

    return gaps


def _generate_recommendations(
    job: JobProfile,
    candidate: CandidateProfile,
    gap_results: list[dict],
) -> list[dict]:
    """Stub: Generate actionable recommendations for each gap."""
    recommendations = []

    type_mapping = {
        "missing": "upskill",
        "weak": "upskill",
        "outdated": "certify",
    }

    for gap in gap_results:
        rec_type = type_mapping.get(gap["gap_type"], "upskill")
        priority = "high" if gap["severity"] in ("critical", "major") else "medium"

        recommendations.append({
            "type": rec_type,
            "priority": priority,
            "title": f"Develop {gap['job_skill_name']} proficiency",
            "description": f"Build hands-on experience with {gap['job_skill_name']} to meet job requirements.",
            "rationale": f"This role requires {gap['job_skill_name']} at {gap['required_level']} level. "
                        f"Your current level is {gap['candidate_level']}.",
            "action_items": [
                f"Complete an online course on {gap['job_skill_name']}",
                f"Build a portfolio project demonstrating {gap['job_skill_name']}",
                f"Practice with real-world {gap['job_skill_name']} scenarios",
            ],
            "resources": [
                {"type": "course", "title": f"{gap['job_skill_name']} Fundamentals", "url": "https://example.com/course"},
                {"type": "documentation", "title": f"Official {gap['job_skill_name']} Docs", "url": "https://example.com/docs"},
            ],
            "estimated_effort_hours": 40 if priority == "high" else 20,
            "estimated_impact": 0.8 if priority == "high" else 0.5,
            "confidence_score": 0.7,
        })

    return recommendations