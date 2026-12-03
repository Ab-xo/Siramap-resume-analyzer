import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Text, ForeignKey, Integer, Index, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB
from app.core.database import Base


class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    resume_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("resumes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    job_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("job_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    candidate_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("candidate_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    skill_matches: Mapped[list[dict]] = mapped_column(JSONB, nullable=False, default=list)
    gap_results: Mapped[list[dict]] = mapped_column(JSONB, nullable=False, default=list)
    recommendations: Mapped[list[dict]] = mapped_column(JSONB, nullable=False, default=list)
    analysis_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="pending",
    )  # pending | processing | completed | failed
    error_details: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    resume: Mapped["Resume"] = relationship("Resume", back_populates="analyses")
    job_profile: Mapped["JobProfile"] = relationship("JobProfile", back_populates="analyses")
    candidate_profile: Mapped["CandidateProfile"] = relationship(
        "CandidateProfile", back_populates="analyses"
    )

    __table_args__ = (
        Index("ix_analyses_resume_id", "resume_id"),
        Index("ix_analyses_job_id", "job_id"),
        Index("ix_analyses_candidate_id", "candidate_id"),
    )

    def __repr__(self) -> str:
        return f"<Analysis id={self.id} resume_id={self.resume_id} job_id={self.job_id}>"