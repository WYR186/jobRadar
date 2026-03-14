"""
Feedback Service v1 — Phase 5.

Records user feedback events on jobs.
Covers full hiring funnel: applied -> OA -> interview -> offer/rejected.

Data is preserved for future calibration / personalization.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from core.schemas.notification import FeedbackEventRecord
from infra.db.models.user import FeedbackEvent
from infra.db.models.scoring import JobScore
from infra.db.models.job import Job
from infra.logging_config import get_logger

logger = get_logger(__name__)

VALID_EVENT_TYPES = {
    "applied",
    "skipped",
    "bookmarked",
    "oa_received",
    "phone_screen",
    "interview",
    "final_round",
    "rejected",
    "offer",
    "withdrawn",
}


class FeedbackService:
    def __init__(self, db: Session):
        self.db = db

    def record(self, event: FeedbackEventRecord) -> FeedbackEvent:
        """
        Record a feedback event for a job.

        Automatically snapshots the current score at time of feedback
        (useful for calibration — did high-score jobs get further?).
        """
        if event.event_type not in VALID_EVENT_TYPES:
            raise ValueError(f"Invalid event_type '{event.event_type}'. Valid: {sorted(VALID_EVENT_TYPES)}")

        job = (
            self.db.query(Job)
            .filter(
                Job.id == event.job_id,
                Job.owner_user_id == (event.user_id or "default"),
            )
            .first()
        )
        if not job:
            raise ValueError(f"Job not found in user scope: {event.job_id}")

        # Snapshot current score if not provided
        score_snapshot = event.score_snapshot
        classification_snapshot = event.classification_snapshot
        if score_snapshot is None:
            score_record = (
                self.db.query(JobScore)
                .filter(
                    JobScore.job_id == event.job_id,
                    JobScore.user_id == (event.user_id or "default"),
                )
                .order_by(JobScore.scored_at.desc())
                .first()
            )
            if score_record:
                score_snapshot = score_record.total_score
                classification_snapshot = score_record.classification_label

        db_event = FeedbackEvent(
            id=str(uuid.uuid4()),
            job_id=event.job_id,
            user_id=event.user_id or "default",
            action=event.event_type,  # map event_type -> action
            resume_used=event.resume_used,
            stage=event.stage or event.event_type,
            score_snapshot=score_snapshot,
            classification_snapshot=classification_snapshot,
            metadata_json=event.metadata or {},
            notes=event.notes,
        )

        self.db.add(db_event)
        self.db.commit()
        self.db.refresh(db_event)

        logger.info(
            "feedback_recorded",
            job_id=event.job_id,
            event_type=event.event_type,
            score_snapshot=score_snapshot,
        )

        return db_event

    def get_feedback(
        self,
        user_id: str,
        job_id: Optional[str] = None,
        event_type: Optional[str] = None,
        limit: int = 50,
    ) -> list[FeedbackEvent]:
        q = (
            self.db.query(FeedbackEvent)
            .filter(FeedbackEvent.user_id == user_id)
            .order_by(FeedbackEvent.created_at.desc())
        )
        if job_id:
            q = q.filter(FeedbackEvent.job_id == job_id)
        if event_type:
            q = q.filter(FeedbackEvent.action == event_type)
        return q.limit(limit).all()

    def get_funnel_stats(self, user_id: str) -> dict:
        """Return counts per event type — useful for dashboard/demo."""
        from sqlalchemy import func
        results = (
            self.db.query(FeedbackEvent.action, func.count(FeedbackEvent.id))
            .filter(FeedbackEvent.user_id == user_id)
            .group_by(FeedbackEvent.action)
            .all()
        )
        return {action: count for action, count in results}
