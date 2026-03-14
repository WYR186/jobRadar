"""
Notification Service v1 — Phase 5.

Orchestrates:
  1. Routing decision (should we notify? how?)
  2. Dedup check (already notified for this job?)
  3. Build notification payload
  4. Dispatch to channels
  5. Persist notification record

Console channel: always real (prints to stdout/log).
Slack / Email: placeholder — config-gated, real send not implemented.
"""
from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from core.schemas.notification import (
    NotificationPayload, NotificationMode, NotificationState, NotificationChannel
)
from core.services.notification_router import decide_routing, RoutingDecision
from core.services.scoring_service import ScoringService
from core.services.notification_channels import build_notification_dispatchers
from core.services.user_scope import default_user_id
from infra.config import get_settings
from infra.db.models.notification import Notification
from infra.db.models.job import Job
from infra.db.models.user import UserPreferences as UserPreferencesModel
from infra.logging_config import get_logger

logger = get_logger(__name__)

DEFAULT_USER_ID = default_user_id()


class NotificationService:
    def __init__(self, db: Session, user_id: str = DEFAULT_USER_ID):
        self.db = db
        self.user_id = user_id or DEFAULT_USER_ID
        self.settings = get_settings()
        self.dispatchers = build_notification_dispatchers(self.settings)

    def notify_job(
        self,
        job_id: str,
        force: bool = False,
        user_id: Optional[str] = None,
    ) -> dict:
        """
        Full notification pipeline for a single job.

        Returns a summary dict with what was done.
        """
        effective_user_id = user_id or self.user_id
        job = (
            self.db.query(Job)
            .filter(
                Job.id == job_id,
                Job.owner_user_id == effective_user_id,
            )
            .first()
        )
        if not job:
            return {"status": "error", "reason": f"Job not found: {job_id}"}

        # Get score
        svc = ScoringService(self.db)
        score = svc.get_score(job_id, user_id=effective_user_id)
        if not score:
            return {"status": "skipped", "reason": "Job not yet scored — run /score first"}

        # Get user preferences
        prefs = self._load_prefs(effective_user_id)

        # Routing decision
        routing = decide_routing(
            classification=score.classification.value,
            overall_score=score.overall_score,
            sponsorship_status=score.eligibility.sponsor_reason or "unknown",
            user_notify_threshold=prefs.notify_above_score if prefs else 0.60,
            user_channels=prefs.notification_channels if prefs else ["console"],
        )

        if not routing.should_notify:
            logger.info("notification_skipped", job_id=job_id, reason=routing.reason)
            self._persist_notification(
                job,
                score,
                routing,
                NotificationState.SKIPPED,
                payload=None,
                user_id=effective_user_id,
            )
            return {"status": "skipped", "mode": routing.mode.value, "reason": routing.reason}

        # Dedup check
        if not force:
            dedup_key = _build_dedup_key(job_id, routing.mode.value, effective_user_id)
            if self._is_duplicate(dedup_key, effective_user_id):
                return {"status": "duplicate", "reason": "Already notified for this job in this mode"}

        # Build payload
        payload = self._build_payload(job, score, routing)

        # Dispatch
        dispatched_channels: list[str] = []
        for channel in routing.channels:
            success = self._dispatch(channel, payload)
            if success:
                dispatched_channels.append(channel)

        # Persist
        notif = self._persist_notification(
            job,
            score,
            routing,
            NotificationState.SENT,
            payload,
            user_id=effective_user_id,
        )
        notif.sent_at = datetime.utcnow()
        self.db.commit()

        logger.info(
            "notification_sent",
            job_id=job_id,
            mode=routing.mode.value,
            channels=dispatched_channels,
            classification=score.classification.value,
        )

        return {
            "status": "sent",
            "notification_id": notif.id,
            "mode": routing.mode.value,
            "channels": dispatched_channels,
            "classification": score.classification.value,
            "user_scope": effective_user_id,
        }

    def get_notifications(
        self,
        limit: int = 50,
        state: Optional[str] = None,
        user_id: Optional[str] = None,
    ) -> list[Notification]:
        effective_user_id = user_id or self.user_id
        q = self.db.query(Notification).order_by(Notification.created_at.desc())
        q = q.filter(Notification.user_id == effective_user_id)
        if state:
            q = q.filter(Notification.state == state)
        return q.limit(limit).all()

    def get_latest_notification(self, job_id: str, user_id: Optional[str] = None) -> Optional[Notification]:
        effective_user_id = user_id or self.user_id
        return (
            self.db.query(Notification)
            .filter(
                Notification.job_id == job_id,
                Notification.user_id == effective_user_id,
            )
            .order_by(Notification.created_at.desc())
            .first()
        )

    # ------------------------------------------------------------------
    # Dispatch (channel implementations)
    # ------------------------------------------------------------------

    def _dispatch(self, channel: str, payload: NotificationPayload) -> bool:
        dispatcher = self.dispatchers.get(channel)
        if not dispatcher:
            logger.warning("unknown_channel", channel=channel)
            return False
        return dispatcher.send(payload)

    # ------------------------------------------------------------------
    # Build & persist
    # ------------------------------------------------------------------

    def _build_payload(self, job: Job, score, routing: RoutingDecision) -> NotificationPayload:
        exp = score.explanation
        return NotificationPayload(
            channel=routing.channels[0] if routing.channels else "console",
            mode=routing.mode.value,
            job_id=job.id,
            title=job.title,
            company=job.company_name,
            location=job.location,
            job_url=job.apply_url or job.source_url,
            classification=score.classification.value,
            sponsorship_status=job.sponsorship_status or "unknown",
            sponsor_verdict=exp.sponsor_verdict if exp else "",
            total_score=score.overall_score,
            recommended_resume=score.best_resume_variant,
            key_reasons=exp.top_reasons if exp else [],
            red_flags=exp.red_flags if exp else [],
            caution_notes=exp.caution_notes if exp else [],
        )

    def _persist_notification(
        self,
        job: Job,
        score,
        routing: RoutingDecision,
        state: NotificationState,
        payload: Optional[NotificationPayload],
        user_id: str,
    ) -> Notification:
        dedup_key = _build_dedup_key(job.id, routing.mode.value, user_id)
        score_snapshot = {"overall_score": score.overall_score, "classification": score.classification.value} if score else {}

        notif = Notification(
            id=str(uuid.uuid4()),
            job_id=job.id,
            user_id=user_id,
            channel=routing.channels[0] if routing.channels else "console",
            mode=routing.mode.value,
            state=state.value,
            schema_version="2.0",
            title=job.title,
            company=job.company_name,
            job_url=job.apply_url or job.source_url,
            sponsorship_status=job.sponsorship_status or "unknown",
            total_score=score.overall_score if score else 0.0,
            recommended_resume=score.best_resume_variant if score else None,
            key_reasons=score.explanation.top_reasons[:4] if (score and score.explanation) else [],
            dedup_key=dedup_key,
            payload_json=payload.model_dump() if payload else {},
            score_snapshot=score_snapshot,
        )
        self.db.add(notif)
        self.db.commit()
        self.db.refresh(notif)
        return notif

    def _is_duplicate(self, dedup_key: str, user_id: str) -> bool:
        """Check if we've already sent a notification for this job+mode recently."""
        from datetime import timedelta
        since = datetime.utcnow() - timedelta(hours=24)
        existing = (
            self.db.query(Notification)
            .filter(
                Notification.dedup_key == dedup_key,
                Notification.user_id == user_id,
                Notification.state == NotificationState.SENT.value,
                Notification.created_at >= since,
            )
            .first()
        )
        return existing is not None

    def _load_prefs(self, user_id: str):
        record = (
            self.db.query(UserPreferencesModel)
            .filter(UserPreferencesModel.user_id == user_id)
            .first()
        )
        if not record:
            return None
        from core.schemas.user import UserPreferences
        return UserPreferences(
            notification_channels=record.notification_channels or self.settings.effective_notification_channels,
            notify_above_score=record.notify_above_score or 0.60,
        )


def _build_dedup_key(job_id: str, mode: str, user_id: str) -> str:
    raw = f"{user_id}:{job_id}:{mode}"
    return hashlib.sha256(raw.encode()).hexdigest()[:32]
