from datetime import datetime
from sqlalchemy import String, Text, Float, Boolean, DateTime, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from infra.db.base import Base


class JobScore(Base):
    __tablename__ = "job_scores"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    job_id: Mapped[str] = mapped_column(String(64), ForeignKey("jobs.id"), nullable=False)
    user_id: Mapped[str] = mapped_column(String(64), nullable=False, default="default", index=True)
    resume_id: Mapped[str | None] = mapped_column(String(64), ForeignKey("resumes.id"))
    schema_version: Mapped[str] = mapped_column(String(16), default="1.0")
    scoring_version: Mapped[str] = mapped_column(String(32), default="0.1")

    total_score: Mapped[float] = mapped_column(Float, nullable=False)
    sponsorship_score: Mapped[float] = mapped_column(Float, default=0.0)
    skill_match_score: Mapped[float] = mapped_column(Float, default=0.0)
    domain_match_score: Mapped[float] = mapped_column(Float, default=0.0)
    level_match_score: Mapped[float] = mapped_column(Float, default=0.0)
    recency_score: Mapped[float] = mapped_column(Float, default=0.0)

    recommended_resume_id: Mapped[str | None] = mapped_column(String(64))
    recommended_resume_variant: Mapped[str | None] = mapped_column(String(64))

    worth_applying: Mapped[bool] = mapped_column(Boolean, default=False)
    priority: Mapped[str] = mapped_column(String(16), default="normal")

    breakdown_json: Mapped[dict] = mapped_column(JSON, default=dict)
    scored_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Phase 4 columns
    classification_label: Mapped[str | None] = mapped_column(String(32), index=True)
    eligibility_score: Mapped[float | None] = mapped_column(Float)
    tech_fit_score: Mapped[float | None] = mapped_column(Float)
    project_relevance_score: Mapped[float | None] = mapped_column(Float)
    risk_penalty: Mapped[float | None] = mapped_column(Float)
    resume_route_scores: Mapped[list | None] = mapped_column(JSON)
    explanation_json: Mapped[dict | None] = mapped_column(JSON)
    classifier_version: Mapped[str | None] = mapped_column(String(32))

    job: Mapped["Job"] = relationship(back_populates="scores")
