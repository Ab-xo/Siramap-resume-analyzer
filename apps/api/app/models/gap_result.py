from sqlalchemy import func
import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Text, ForeignKey, Numeric, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB
from app.core.database import Base


class GapResult(Base):
    __tablename__ = "gap_results"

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
    job_skill_name: Mapped[str] = mapped_column(String(255), nullable=False)
    gap_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )  # missing | weak | outdated
    severity: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )  # critical | major | minor | nice-to-have
    required_level: Mapped[str | None] = mapped_column(String(50), nullable=True)
    candidate_level: Mapped[str | None] = mapped_column(String(50), nullable=True)
    years_gap: Mapped[float | None] = mapped_column(nullable=True)
    impact_score: Mapped[float | None] = mapped_column(Numeric(4, 3), nullable=True)  # 0.000 - 1.000
    recommendation_ids: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    context: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        Index("ix_gap_results_analysis_id", "analysis_id"),
        Index("ix_gap_results_gap_type", "gap_type"),
        Index("ix_gap_results_severity", "severity"),
    )

    def __repr__(self) -> str:
        return f"<GapResult id={self.id} job_skill={self.job_skill_name} type={self.gap_type} severity={self.severity}>"