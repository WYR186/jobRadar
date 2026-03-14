from datetime import datetime
from sqlalchemy import String, Text, Boolean, Float, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column
from infra.db.base import Base


class UserPreferences(Base):
    __tablename__ = "user_preferences"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(64), unique=True, default="default")
    schema_version: Mapped[str] = mapped_column(String(16), default="1.0")

    require_sponsorship: Mapped[bool] = mapped_column(Boolean, default=True)
    visa_status: Mapped[str] = mapped_column(String(32), default="F1-OPT")

    target_job_types: Mapped[list] = mapped_column(JSON, default=list)
    target_domains: Mapped[list] = mapped_column(JSON, default=list)
    target_locations: Mapped[list] = mapped_column(JSON, default=list)
    remote_ok: Mapped[bool] = mapped_column(Boolean, default=True)

    min_score_threshold: Mapped[float] = mapped_column(Float, default=0.4)
    blocked_companies: Mapped[list] = mapped_column(JSON, default=list)
    blocked_keywords: Mapped[list] = mapped_column(JSON, default=list)

    notification_channels: Mapped[list] = mapped_column(JSON, default=list)
    notify_above_score: Mapped[float] = mapped_column(Float, default=0.6)

    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class FeedbackEvent(Base):
    __tablename__ = "feedback_events"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    job_id: Mapped[str] = mapped_column(String(64), nullable=False)
    user_id: Mapped[str] = mapped_column(String(64), default="default")
    schema_version: Mapped[str] = mapped_column(String(16), default="1.0")

    action: Mapped[str] = mapped_column(String(32), nullable=False)
    resume_used: Mapped[str | None] = mapped_column(String(64))
    notes: Mapped[str | None] = mapped_column(Text)

    # Phase 5 additions
    stage: Mapped[str | None] = mapped_column(String(64))
    score_snapshot: Mapped[float | None] = mapped_column(Float)
    classification_snapshot: Mapped[str | None] = mapped_column(String(32))
    metadata_json: Mapped[dict | None] = mapped_column(JSON)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
