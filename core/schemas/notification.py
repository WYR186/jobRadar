"""
Notification schema contracts — Phase 5.

Schema v2.0.
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum

NOTIFICATION_SCHEMA_VERSION = "2.0"


class NotificationChannel(str, Enum):
    CONSOLE = "console"
    SLACK = "slack"
    EMAIL = "email"


class NotificationMode(str, Enum):
    REALTIME = "realtime"   # Immediately when job scored above threshold
    DIGEST = "digest"       # Batched daily/periodic
    DASHBOARD_ONLY = "dashboard_only"  # No push, visible in UI only


class NotificationState(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    SKIPPED = "skipped"
    FAILED = "failed"


class DigestEntry(BaseModel):
    """Single job entry in a digest."""
    job_id: str
    title: str
    company: str
    location: Optional[str] = None
    apply_url: Optional[str] = None

    classification: str   # Qualified | Stretch | Low Chance
    overall_score: float
    sponsorship_status: str
    sponsor_verdict: str

    best_resume: Optional[str] = None
    top_reasons: list[str] = Field(default_factory=list)
    red_flags: list[str] = Field(default_factory=list)


class DigestPayload(BaseModel):
    """Payload for a periodic digest notification."""
    schema_version: str = Field(default=NOTIFICATION_SCHEMA_VERSION)
    digest_id: Optional[str] = None

    period_start: datetime
    period_end: datetime
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    total_jobs_scored: int = 0
    qualified_count: int = 0
    stretch_count: int = 0
    low_chance_count: int = 0
    blocked_count: int = 0

    # Top entries to show (sorted by score)
    qualified_entries: list[DigestEntry] = Field(default_factory=list)
    stretch_entries: list[DigestEntry] = Field(default_factory=list)

    channel: str = "console"


class NotificationPayload(BaseModel):
    """Payload for a single real-time job notification."""
    schema_version: str = Field(default=NOTIFICATION_SCHEMA_VERSION)
    notification_id: Optional[str] = None
    channel: str = NotificationChannel.CONSOLE.value
    mode: str = NotificationMode.REALTIME.value
    job_id: str

    title: str
    company: str
    location: Optional[str] = None
    job_url: Optional[str] = None

    classification: str = "Unknown"
    sponsorship_status: str = "unknown"
    sponsor_verdict: str = ""
    total_score: float = 0.0

    recommended_resume: Optional[str] = None
    key_reasons: list[str] = Field(default_factory=list)
    red_flags: list[str] = Field(default_factory=list)
    caution_notes: list[str] = Field(default_factory=list)

    sent_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class FeedbackEventRecord(BaseModel):
    """
    User feedback event — Phase 5.
    Tracks the full job application journey.
    """
    schema_version: str = Field(default=NOTIFICATION_SCHEMA_VERSION)
    event_id: Optional[str] = None
    job_id: str
    user_id: str = "default"

    # Event type covers full hiring funnel
    event_type: str = Field(
        ...,
        description="applied|skipped|bookmarked|oa_received|phone_screen|interview|rejected|offer|withdrawn"
    )

    # Which resume was used
    resume_used: Optional[str] = None   # variant name
    resume_id: Optional[str] = None

    # Application stage at time of event
    stage: Optional[str] = None  # e.g. "applied", "oa", "final_round"

    # Score at time of feedback (snapshot for calibration)
    score_snapshot: Optional[float] = None
    classification_snapshot: Optional[str] = None

    # Free-form metadata
    notes: Optional[str] = None
    metadata: dict = Field(default_factory=dict)

    created_at: datetime = Field(default_factory=datetime.utcnow)
