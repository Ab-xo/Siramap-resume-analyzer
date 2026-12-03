"""create core tables for resumes, jobs, analyses, and embeddings

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-02 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB, ENUM
from pgvector.sqlalchemy import Vector

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── resume_versions table (referenced by resumes) ──
    op.create_table(
        "resume_versions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("resume_id", sa.String(36), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("file_key", sa.String(512), nullable=False),
        sa.Column("file_type", sa.String(20), nullable=False),
        sa.Column("file_size", sa.Integer(), nullable=False),
        sa.Column("original_filename", sa.String(512), nullable=False),
        sa.Column("raw_text", sa.Text(), nullable=True),
        sa.Column(
            "parse_status",
            sa.Enum("pending", "processing", "complete", "failed", name="parsestatus"),
            nullable=False,
            server_default="pending",
        ),
        sa.Column("parse_error", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index("ix_resume_versions_resume_id", "resume_versions", ["resume_id"])
    op.create_index("ix_resume_versions_version_number", "resume_versions", ["resume_id", "version_number"], unique=True)

    # ── resumes table ──
    op.create_table(
        "resumes",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("current_version_id", sa.String(36), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["current_version_id"], ["resume_versions.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_resumes_user_id", "resumes", ["user_id"])

    # ── candidate_profiles table ──
    op.create_table(
        "candidate_profiles",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("resume_version_id", sa.String(36), nullable=False, unique=True),
        sa.Column("skills", JSONB(), nullable=False, server_default="[]"),
        sa.Column("experiences", JSONB(), nullable=False, server_default="[]"),
        sa.Column("education", JSONB(), nullable=False, server_default="[]"),
        sa.Column("certifications", JSONB(), nullable=False, server_default="[]"),
        sa.Column("projects", JSONB(), nullable=False, server_default="[]"),
        sa.Column("languages", JSONB(), nullable=False, server_default="[]"),
        sa.Column(
            "extraction_status",
            sa.Enum("pending", "processing", "complete", "failed", name="extractionstatus"),
            nullable=False,
            server_default="pending",
        ),
        sa.Column("extraction_error", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["resume_version_id"], ["resume_versions.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_candidate_profiles_resume_version_id", "candidate_profiles", ["resume_version_id"])

    # ── job_profiles table ──
    op.create_table(
        "job_profiles",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("company", sa.String(255), nullable=True),
        sa.Column("location", sa.String(255), nullable=True),
        sa.Column("employment_type", sa.String(50), nullable=True),
        sa.Column("seniority_level", sa.String(50), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("must_have_skills", JSONB(), nullable=False, server_default="[]"),
        sa.Column("nice_to_have_skills", JSONB(), nullable=False, server_default="[]"),
        sa.Column("responsibilities", JSONB(), nullable=False, server_default="[]"),
        sa.Column("qualifications", JSONB(), nullable=False, server_default="[]"),
        sa.Column("benefits", JSONB(), nullable=False, server_default="[]"),
        sa.Column("source_url", sa.String(1024), nullable=True),
        sa.Column("source_text", sa.Text(), nullable=True),
        sa.Column(
            "extraction_status",
            sa.Enum("pending", "processing", "complete", "failed", name="extractionstatus"),
            nullable=False,
            server_default="pending",
        ),
        sa.Column("extraction_error", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_job_profiles_user_id", "job_profiles", ["user_id"])

    # ── analyses table ──
    op.create_table(
        "analyses",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), nullable=False),
        sa.Column("resume_id", sa.String(36), nullable=False),
        sa.Column("job_id", sa.String(36), nullable=False),
        sa.Column("candidate_id", sa.String(36), nullable=False),
        sa.Column(
            "analysis_status",
            sa.Enum("pending", "processing", "completed", "failed", name="analysisstatus"),
            nullable=False,
            server_default="pending",
        ),
        sa.Column("error_details", sa.Text(), nullable=True),
        sa.Column("skill_matches", JSONB(), nullable=False, server_default="[]"),
        sa.Column("gap_results", JSONB(), nullable=False, server_default="[]"),
        sa.Column("recommendations", JSONB(), nullable=False, server_default="[]"),
        sa.Column("overall_match_score", sa.Float(), nullable=True),
        sa.Column("skill_match_score", sa.Float(), nullable=True),
        sa.Column("experience_match_score", sa.Float(), nullable=True),
        sa.Column("education_match_score", sa.Float(), nullable=True),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["resume_id"], ["resumes.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["job_id"], ["job_profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["candidate_id"], ["candidate_profiles.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_analyses_user_id", "analyses", ["user_id"])
    op.create_index("ix_analyses_resume_id", "analyses", ["resume_id"])
    op.create_index("ix_analyses_job_id", "analyses", ["job_id"])

    # ── skill_matches table ──
    op.create_table(
        "skill_matches",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("analysis_id", sa.String(36), nullable=False),
        sa.Column("job_skill_name", sa.String(255), nullable=False),
        sa.Column("candidate_skill_name", sa.String(255), nullable=True),
        sa.Column(
            "match_type",
            sa.Enum("direct", "transferable", "adjacent", "implicit", "missing", name="matchtype"),
            nullable=False,
        ),
        sa.Column(
            "evidence_strength",
            sa.Enum("strong", "moderate", "weak", "inferred", name="evidencestrength"),
            nullable=False,
        ),
        sa.Column("lexical_score", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("semantic_score", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("structural_score", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("final_score", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("evidence_quotes", JSONB(), nullable=False, server_default="[]"),
        sa.Column("context", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["analysis_id"], ["analyses.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_skill_matches_analysis_id", "skill_matches", ["analysis_id"])

    # ── gap_results table ──
    op.create_table(
        "gap_results",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("analysis_id", sa.String(36), nullable=False),
        sa.Column("job_skill_name", sa.String(255), nullable=False),
        sa.Column(
            "gap_type",
            sa.Enum("missing", "weak", "outdated", name="gaptype"),
            nullable=False,
        ),
        sa.Column(
            "severity",
            sa.Enum("critical", "major", "minor", "nice-to-have", name="severity"),
            nullable=False,
        ),
        sa.Column("required_level", sa.String(50), nullable=True),
        sa.Column("candidate_level", sa.String(50), nullable=True),
        sa.Column("years_gap", sa.Float(), nullable=True),
        sa.Column("impact_score", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("recommendation_ids", JSONB(), nullable=False, server_default="[]"),
        sa.Column("context", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["analysis_id"], ["analyses.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_gap_results_analysis_id", "gap_results", ["analysis_id"])

    # ── recommendations table ──
    op.create_table(
        "recommendations",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("analysis_id", sa.String(36), nullable=False),
        sa.Column("gap_id", sa.String(36), nullable=True),
        sa.Column(
            "type",
            sa.Enum("upskill", "certify", "project", "reframe", "highlight", "networking", "interview_prep", name="recommendationtype"),
            nullable=False,
        ),
        sa.Column(
            "priority",
            sa.Enum("high", "medium", "low", name="priority"),
            nullable=False,
        ),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("rationale", sa.Text(), nullable=True),
        sa.Column("action_items", JSONB(), nullable=False, server_default="[]"),
        sa.Column("resources", JSONB(), nullable=False, server_default="[]"),
        sa.Column("estimated_effort_hours", sa.Integer(), nullable=True),
        sa.Column("estimated_impact", sa.Float(), nullable=True),
        sa.Column("confidence_score", sa.Float(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["analysis_id"], ["analyses.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["gap_id"], ["gap_results.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_recommendations_analysis_id", "recommendations", ["analysis_id"])
    op.create_index("ix_recommendations_gap_id", "recommendations", ["gap_id"])

    # ── embeddings table (with pgvector) ──
    # Note: pgvector extension must be enabled in the database first
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.create_table(
        "embeddings",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("entity_type", sa.String(50), nullable=False),  # resume, job, skill, analysis
        sa.Column("entity_id", sa.String(36), nullable=False),
        sa.Column("content_hash", sa.String(64), nullable=False),
        sa.Column("vector", Vector(1536), nullable=False),
        sa.Column("model_name", sa.String(100), nullable=False),
        sa.Column("model_version", sa.String(50), nullable=True),
        sa.Column("dimensions", sa.Integer(), nullable=False, server_default="1536"),
        sa.Column("metadata", JSONB(), nullable=False, server_default="{}"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["entity_id"], ["analyses.id"], ondelete="CASCADE"),  # example FK, adjust as needed
    )
    op.create_index("ix_embeddings_entity", "embeddings", ["entity_type", "entity_id"], unique=True)
    op.create_index("ix_embeddings_content_hash", "embeddings", ["content_hash"])

    # Create HNSW index for vector similarity search (pgvector)
    # This requires pgvector extension and will be created after the table
    op.execute(
        "CREATE INDEX ix_embeddings_vector_hnsw ON embeddings "
        "USING hnsw (vector vector_cosine_ops) "
        "WITH (m = 16, ef_construction = 64)"
    )


def downgrade() -> None:
    # Drop HNSW index first
    op.execute("DROP INDEX IF EXISTS ix_embeddings_vector_hnsw")

    # Drop tables in reverse dependency order
    op.drop_index("ix_recommendations_gap_id", table_name="recommendations")
    op.drop_index("ix_recommendations_analysis_id", table_name="recommendations")
    op.drop_table("recommendations")

    op.drop_index("ix_gap_results_analysis_id", table_name="gap_results")
    op.drop_table("gap_results")

    op.drop_index("ix_skill_matches_analysis_id", table_name="skill_matches")
    op.drop_table("skill_matches")

    op.drop_index("ix_analyses_job_id", table_name="analyses")
    op.drop_index("ix_analyses_resume_id", table_name="analyses")
    op.drop_index("ix_analyses_user_id", table_name="analyses")
    op.drop_table("analyses")

    op.drop_index("ix_job_profiles_user_id", table_name="job_profiles")
    op.drop_table("job_profiles")

    op.drop_index("ix_candidate_profiles_resume_version_id", table_name="candidate_profiles")
    op.drop_table("candidate_profiles")

    op.drop_index("ix_resumes_user_id", table_name="resumes")
    op.drop_table("resumes")

    op.drop_index("ix_resume_versions_version_number", table_name="resume_versions")
    op.drop_index("ix_resume_versions_resume_id", table_name="resume_versions")
    op.drop_table("resume_versions")

    # Drop custom enums
    op.execute("DROP TYPE IF EXISTS parsestatus")
    op.execute("DROP TYPE IF EXISTS extractionstatus")
    op.execute("DROP TYPE IF EXISTS analysisstatus")
    op.execute("DROP TYPE IF EXISTS matchtype")
    op.execute("DROP TYPE IF EXISTS evidencestrength")
    op.execute("DROP TYPE IF EXISTS gaptype")
    op.execute("DROP TYPE IF EXISTS severity")
    op.execute("DROP TYPE IF EXISTS recommendationtype")
    op.execute("DROP TYPE IF EXISTS priority")

    # Drop pgvector extension (optional, might be used by other tables)
    # op.execute("DROP EXTENSION IF EXISTS vector")