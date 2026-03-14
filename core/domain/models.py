"""
Domain model re-exports. The canonical domain models live in core/schemas/.
This module provides a single import point for domain-layer code.
"""
from core.schemas.job import CanonicalJob, ExtractionResult, SponsorshipStatus, JobType, JobLevel
from core.schemas.resume import ResumeFeatureSet
from core.schemas.scoring import ScoreResult
from core.schemas.notification import NotificationPayload
from core.schemas.user import UserPreferences, FeedbackEvent

# Legacy compatibility alias: ScoreResult now embeds full breakdown dimensions.
ScoreBreakdown = dict

__all__ = [
    "CanonicalJob", "ExtractionResult", "SponsorshipStatus", "JobType", "JobLevel",
    "ResumeFeatureSet",
    "ScoreResult", "ScoreBreakdown",
    "NotificationPayload",
    "UserPreferences", "FeedbackEvent",
]
