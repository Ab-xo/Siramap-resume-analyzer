from sqlalchemy import func
import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Text, ForeignKey, Numeric, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB
from app.core.database import Base


class Recommendation(Base):
    __tablename__ = "recommendations"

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
    gap_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("gap_results.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )  # upskill | certify | project | reframe | highlight | networking | interview_prep
    priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )  # high | medium | low
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    action_items: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    resources: Mapped[list[dict]] = mapped_column(JSONB, nullable=False, default=list)
    estimated_effort_hours: Mapped[int | None] = mapped_column(nullable=True)
    estimated_impact: Mapped[float | None] = mapped_column(Numeric(4, 3), nullable=True)  # 0.000 - 1.000
    confidence_score: Mapped[float | None] = mapped_column(Numeric(4, 3), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        Index("ix_recommendations_analysis_id", "analysis_id"),
        Index("ix_recommendations_gap_id", "gap_id"),
        Index("ix_recommendations_type", "type"),
        Index("ix_recommendations_priority", "priority"),
    )

    def __repr__(self) -> str:
        return f"<Recommendation id={self.id} type={self.type} priority={self.priority}>"