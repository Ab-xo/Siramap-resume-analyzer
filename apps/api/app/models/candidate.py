from sqlalchemy import func
import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Text, ForeignKey, func, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB
from app.core.database import Base


class CandidateProfile(Base):
    __tablename__ = "candidate_profiles"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    resume_version_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("resume_versions.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    canonical_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    headline: Mapped[str | None] = mapped_column(String(500), nullable=True)
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    links: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    total_years_experience: Mapped[float | None] = mapped_column(nullable=True)
    skills: Mapped[list[dict]] = mapped_column(JSONB, nullable=False, default=list)
    experiences: Mapped[list[dict]] = mapped_column(JSONB, nullable=False, default=list)
    education: Mapped[list[dict]] = mapped_column(JSONB, nullable=False, default=list)
    certifications: Mapped[list[dict]] = mapped_column(JSONB, nullable=False, default=list)
    projects: Mapped[list[dict]] = mapped_column(JSONB, nullable=False, default=list)
    languages: Mapped[list[dict]] = mapped_column(JSONB, nullable=False, default=list)
    extraction_model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    extraction_version: Mapped[str | None] = mapped_column(String(50), nullable=True)
    extracted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    confidence_score: Mapped[float | None] = mapped_column(nullable=True)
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

    resume_version: Mapped["ResumeVersion"] = relationship(
        "ResumeVersion", back_populates="candidate_profile"
    )
    analyses: Mapped[list["Analysis"]] = relationship(
        "Analysis", back_populates="candidate_profile", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_candidate_profiles_resume_version_id", "resume_version_id"),
    )

    def __repr__(self) -> str:
        return f"<CandidateProfile id={self.id} resume_version_id={self.resume_version_id}>"