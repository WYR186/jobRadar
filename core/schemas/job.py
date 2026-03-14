"""
Canonical job schema — the shared contract for all job data in JobRadar.
This schema is frozen. Do not modify without updating schema_version.
"""
from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum


SCHEMA_VERSION = "1.0"


class SponsorshipStatus(str, Enum):
    CONFIRMED = "confirmed"       # JD explicitly says they sponsor
    LIKELY = "likely"             # Historically sponsors, no explicit denial
    UNKNOWN = "unknown"           # Cannot determine
    UNLIKELY = "unlikely"         # No history, startup, etc.
    DENIED = "denied"             # JD explicitly says no sponsorship


class JobType(str, Enum):
    INTERN = "intern"
    NEW_GRAD = "new_grad"
    FULL_TIME = "full_time"
    UNKNOWN = "unknown"


class JobLevel(str, Enum):
    INTERN = "intern"
    ENTRY = "entry"
    MID = "mid"
    SENIOR = "senior"
    UNKNOWN = "unknown"


class CanonicalJob(BaseModel):
    """Canonical normalized job record. Used across ingestion, scoring, notifications."""

    schema_version: str = Field(default=SCHEMA_VERSION, description="Schema version for migration tracking")

    # Identity
    id: Optional[str] = None
    source: str = Field(..., description="Where this job came from: linkedin, greenhouse, lever, manual, etc.")
    source_url: Optional[str] = None
    source_job_id: Optional[str] = None

    # Core fields
    title: str
    company: str
    location: Optional[str] = None
    remote: Optional[bool] = None
    job_type: JobType = JobType.UNKNOWN
    level: JobLevel = JobLevel.UNKNOWN

    # Visa / Work Auth
    sponsorship_status: SponsorshipStatus = SponsorshipStatus.UNKNOWN
    sponsorship_notes: Optional[str] = None
    us_work_auth_required: Optional[bool] = None

    # Content
    raw_description: Optional[str] = None
    normalized_description: Optional[str] = None

    # Apply URL (may differ from source_url — e.g. source_url is the listing page, apply_url is the form)
    apply_url: Optional[str] = None

    # Input tracking
    content_hash: Optional[str] = None       # SHA256 of raw_description — used for dedup
    ingestion_method: str = "manual"          # manual | url_fetch | api | scraper

    # Tags
    tech_stack: list[str] = Field(default_factory=list)
    domains: list[str] = Field(default_factory=list)   # e.g. ["ml", "systems", "web"]
    teams: list[str] = Field(default_factory=list)

    # Metadata
    posted_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


# ExtractionResult moved to core/schemas/extraction.py (Phase 3)
# Re-exported here for backwards compatibility
from core.schemas.extraction import ExtractionResult  # noqa: F401
