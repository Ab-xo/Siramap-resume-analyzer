from sqlalchemy import func
import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Text, ForeignKey, Integer, Numeric, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB
from app.core.database import Base


class SkillMatch(Base):
    __tablename__ = "skill_matches"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    analysis_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("analyses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    job_skill_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    candidate_skill_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    job_skill_name: Mapped[str] = mapped_column(String(255), nullable=False)
    candidate_skill_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    match_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )  # direct | transferable | adjacent | implicit | missing
    evidence_strength: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )  # strong | moderate | weak | inferred
    lexical_score: Mapped[float | None] = mapped_column(Numeric(4, 3), nullable=True)  # 0.000 - 1.000
    semantic_score: Mapped[float | None] = mapped_column(Numeric(4, 3), nullable=True)
    structural_score: Mapped[float | None] = mapped_column(Numeric(4, 3), nullable=True)
    final_score: Mapped[float | None] = mapped_column(Numeric(4, 3), nullable=True)
    evidence_quotes: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    context: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        Index("ix_skill_matches_analysis_id", "analysis_id"),
        Index("ix_skill_matches_match_type", "match_type"),
    )

    def __repr__(self) -> str:
        return f"<SkillMatch id={self.id} job_skill={self.job_skill_name} candidate_skill={self.candidate_skill_name} type={self.match_type}>"