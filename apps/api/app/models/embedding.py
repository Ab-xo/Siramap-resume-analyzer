import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, Integer, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from pgvector.sqlalchemy import Vector
from app.core.database import Base


class Embedding(Base):
    __tablename__ = "embeddings"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    source_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )  # resume_version | job_profile | candidate_profile
    source_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    resume_version_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("resume_versions.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    job_profile_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("job_profiles.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    chunk_text: Mapped[str] = mapped_column(nullable=False)
    token_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    embedding: Mapped[list[float]] = mapped_column(Vector(1536), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g., text-embedding-3-small
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    resume_version: Mapped["ResumeVersion"] = relationship(
        "ResumeVersion", back_populates="embeddings"
    )
    job_profile: Mapped["JobProfile"] = relationship(
        "JobProfile", back_populates="embeddings"
    )

    __table_args__ = (
        Index("ix_embeddings_source", "source_type", "source_id"),
        Index("ix_embeddings_resume_version_id", "resume_version_id"),
        Index("ix_embeddings_job_profile_id", "job_profile_id"),
        # HNSW index for vector similarity search (created via migration)
    )

    def __repr__(self) -> str:
        return f"<Embedding id={self.id} source={self.source_type}:{self.source_id} chunk={self.chunk_index}>"