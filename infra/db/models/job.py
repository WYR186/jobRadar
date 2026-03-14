from datetime import datetime
from sqlalchemy import String, Text, Boolean, Float, DateTime, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from infra.db.base import Base


class Company(Base):
    __tablename__ = "companies"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(256), nullable=False, index=True)
    domain: Mapped[str | None] = mapped_column(String(256))
    known_sponsor: Mapped[bool | None] = mapped_column(Boolean)
    sponsor_notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    jobs: Mapped[list["Job"]] = relationship(back_populates="company_rel")


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    owner_user_id: Mapped[str] = mapped_column(String(64), nullable=False, default="default", index=True)
    source: Mapped[str] = mapped_column(String(64), nullable=False)
    source_url: Mapped[str | None] = mapped_column(Text)
    source_job_id: Mapped[str | None] = mapped_column(String(256))
    schema_version: Mapped[str] = mapped_column(String(16), default="1.0")

    title: Mapped[str] = mapped_column(String(512), nullable=False)
    company_id: Mapped[str | None] = mapped_column(String(64), ForeignKey("companies.id"))
    company_name: Mapped[str] = mapped_column(String(256), nullable=False)
    location: Mapped[str | None] = mapped_column(String(256))
    remote: Mapped[bool | None] = mapped_column(Boolean)
    job_type: Mapped[str] = mapped_column(String(32), default="unknown")
    level: Mapped[str] = mapped_column(String(32), default="unknown")

    sponsorship_status: Mapped[str] = mapped_column(String(32), default="unknown")
    sponsorship_notes: Mapped[str | None] = mapped_column(Text)
    us_work_auth_required: Mapped[bool | None] = mapped_column(Boolean)

    tech_stack: Mapped[list] = mapped_column(JSON, default=list)
    domains: Mapped[list] = mapped_column(JSON, default=list)

    apply_url: Mapped[str | None] = mapped_column(Text)
    content_hash: Mapped[str | None] = mapped_column(String(64), index=True)
    ingestion_method: Mapped[str] = mapped_column(String(32), default="manual")
    dedup_key: Mapped[str | None] = mapped_column(String(256), index=True)
    pipeline_status: Mapped[str | None] = mapped_column(String(32), default="imported", index=True)
    score_stale: Mapped[bool | None] = mapped_column(Boolean, default=False)

    posted_at: Mapped[datetime | None] = mapped_column(DateTime)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    company_rel: Mapped["Company | None"] = relationship(back_populates="jobs")
    raw_content: Mapped["JobRawContent | None"] = relationship(back_populates="job", uselist=False)
    extraction: Mapped["JobExtraction | None"] = relationship(back_populates="job", uselist=False)
    scores: Mapped[list["JobScore"]] = relationship(back_populates="job")


class JobRawContent(Base):
    __tablename__ = "job_raw_contents"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    job_id: Mapped[str] = mapped_column(String(64), ForeignKey("jobs.id"), nullable=False, unique=True)
    raw_html: Mapped[str | None] = mapped_column(Text)
    raw_text: Mapped[str | None] = mapped_column(Text)
    fetched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    content_hash: Mapped[str | None] = mapped_column(String(64))
    ingestion_method: Mapped[str] = mapped_column(String(32), default="manual")
    content_length: Mapped[int | None] = mapped_column()

    job: Mapped["Job"] = relationship(back_populates="raw_content")


class JobExtraction(Base):
    __tablename__ = "job_extractions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    job_id: Mapped[str] = mapped_column(String(64), ForeignKey("jobs.id"), nullable=False, unique=True)
    schema_version: Mapped[str] = mapped_column(String(16), default="1.0")
    extractor_version: Mapped[str] = mapped_column(String(32), default="0.1")

    sponsorship_status: Mapped[str] = mapped_column(String(32), default="unknown")
    sponsorship_confidence: Mapped[float] = mapped_column(Float, default=0.0)
    sponsorship_notes: Mapped[str | None] = mapped_column(Text)

    tech_stack: Mapped[list] = mapped_column(JSON, default=list)
    domains: Mapped[list] = mapped_column(JSON, default=list)
    required_skills: Mapped[list] = mapped_column(JSON, default=list)
    preferred_skills: Mapped[list] = mapped_column(JSON, default=list)
    min_experience_years: Mapped[int | None] = mapped_column()

    extraction_method: Mapped[str] = mapped_column(String(32), default="rule_based")
    raw_signals: Mapped[dict] = mapped_column(JSON, default=dict)
    extracted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Phase 3 intelligence fields
    summary: Mapped[str | None] = mapped_column(Text)
    job_family: Mapped[str | None] = mapped_column(String(32))
    red_flags: Mapped[list | None] = mapped_column(JSON, default=list)
    realism_notes: Mapped[list | None] = mapped_column(JSON, default=list)
    work_auth_signals: Mapped[list | None] = mapped_column(JSON, default=list)
    evidence_spans: Mapped[list | None] = mapped_column(JSON, default=list)
    signal_types: Mapped[list | None] = mapped_column(JSON, default=list)
    prompt_version: Mapped[str | None] = mapped_column(String(32))
    pipeline_version: Mapped[str | None] = mapped_column(String(32), default="3.0")

    job: Mapped["Job"] = relationship(back_populates="extraction")
