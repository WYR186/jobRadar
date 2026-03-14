from datetime import datetime
from sqlalchemy import String, Text, Float, DateTime, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from infra.db.base import Base


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    job_id: Mapped[str] = mapped_column(String(64), ForeignKey("jobs.id"), nullable=False)
    user_id: Mapped[str] = mapped_column(String(64), nullable=False, default="default", index=True)
    channel: Mapped[str] = mapped_column(String(32), nullable=False)
    schema_version: Mapped[str] = mapped_column(String(16), default="2.0")

    # Phase 5 additions
    mode: Mapped[str] = mapped_column(String(32), default="realtime")    # realtime | digest | dashboard_only
    state: Mapped[str] = mapped_column(String(32), default="sent")       # pending | sent | skipped | failed
    dedup_key: Mapped[str | None] = mapped_column(String(64), index=True)
    payload_json: Mapped[dict | None] = mapped_column(JSON)
    score_snapshot: Mapped[dict | None] = mapped_column(JSON)

    title: Mapped[str] = mapped_column(String(512))
    company: Mapped[str] = mapped_column(String(256))
    job_url: Mapped[str | None] = mapped_column(Text)
    sponsorship_status: Mapped[str] = mapped_column(String(32))
    total_score: Mapped[float] = mapped_column(Float)
    recommended_resume: Mapped[str | None] = mapped_column(String(64))
    key_reasons: Mapped[list] = mapped_column(JSON, default=list)

    sent_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Digest(Base):
    __tablename__ = "digests"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(64), nullable=False, default="default", index=True)
    period_start: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    period_end: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    generated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    total_jobs: Mapped[int] = mapped_column(default=0)
    qualified_count: Mapped[int] = mapped_column(default=0)
    stretch_count: Mapped[int] = mapped_column(default=0)
    low_chance_count: Mapped[int] = mapped_column(default=0)
    blocked_count: Mapped[int] = mapped_column(default=0)

    channels: Mapped[list] = mapped_column(JSON, default=list)
    payload_json: Mapped[dict | None] = mapped_column(JSON)
