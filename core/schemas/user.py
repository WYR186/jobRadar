"""User preferences and feedback schema contracts."""
from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

SCHEMA_VERSION = "1.0"


class UserPreferences(BaseModel):
    """User job-search preferences for filtering and scoring."""

    schema_version: str = Field(default=SCHEMA_VERSION)

    user_id: str = "default"

    # Visa
    require_sponsorship: bool = True
    visa_status: str = "F1-OPT"   # F1-OPT | H1B | GC | USC

    # Target roles
    target_job_types: list[str] = Field(default_factory=lambda: ["intern", "new_grad"])
    target_domains: list[str] = Field(default_factory=lambda: ["swe", "ml", "data", "systems"])
    target_locations: list[str] = Field(default_factory=list)
    remote_ok: bool = True

    # Filtering
    min_score_threshold: float = 0.4
    blocked_companies: list[str] = Field(default_factory=list)
    blocked_keywords: list[str] = Field(default_factory=list)

    # Notification
    notification_channels: list[str] = Field(default_factory=lambda: ["console"])
    notify_above_score: float = 0.6

    updated_at: datetime = Field(default_factory=datetime.utcnow)


class FeedbackEvent(BaseModel):
    """User feedback on a job (applied, skipped, saved, etc.)."""

    schema_version: str = Field(default=SCHEMA_VERSION)

    event_id: Optional[str] = None
    job_id: str
    user_id: str = "default"

    action: str  # applied | skipped | saved | archived | flagged
    resume_used: Optional[str] = None
    notes: Optional[str] = None

    created_at: datetime = Field(default_factory=datetime.utcnow)
