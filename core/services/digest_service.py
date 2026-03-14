"""
Digest Service v1 — Phase 5.

Generates periodic digests of scored jobs.

Logic:
  1. Query scored jobs in time window (default: last 24h)
  2. Filter by classification + score threshold
  3. Sort: Qualified first, then Stretch
  4. Truncate to max entries
  5. Build DigestPayload
  6. Dispatch via console (or configured channels)
  7. Persist digest record
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from core.schemas.notification import DigestPayload, DigestEntry
from infra.config import get_settings
from infra.db.models.job import Job
from infra.db.models.scoring import JobScore
from infra.db.models.notification import Digest
from infra.logging_config import get_logger

logger = get_logger(__name__)

MAX_QUALIFIED_IN_DIGEST = 5
MAX_STRETCH_IN_DIGEST = 3
STRETCH_MIN_SCORE_IN_DIGEST = 0.50


class DigestService:
    def __init__(self, db: Session, user_id: str = "default"):
        self.db = db
        self.user_id = user_id or "default"

    def generate_digest(
        self,
        hours_back: int = 24,
        channels: list[str] | None = None,
        user_id: Optional[str] = None,
    ) -> DigestPayload:
        """
        Generate and dispatch a digest of recent high-signal jobs.

        Args:
            hours_back: Look at jobs scored in the last N hours
            channels: Override channels (defaults to user prefs)
        """
        effective_user_id = user_id or self.user_id
        now = datetime.utcnow()
        period_start = now - timedelta(hours=hours_back)

        # Get all scored jobs in window
        scores = (
            self.db.query(JobScore)
            .filter(
                JobScore.user_id == effective_user_id,
                JobScore.scored_at >= period_start,
            )
            .order_by(JobScore.total_score.desc())
            .all()
        )

        if not scores:
            logger.info("digest_no_scored_jobs", hours_back=hours_back)

        # Classify counts
        counts = {"Qualified": 0, "Stretch": 0, "Low Chance": 0, "Blocked": 0}
        qualified_entries: list[DigestEntry] = []
        stretch_entries: list[DigestEntry] = []

        for score in scores:
            label = score.classification_label or "Low Chance"
            counts[label] = counts.get(label, 0) + 1

            if label == "Qualified" and len(qualified_entries) < MAX_QUALIFIED_IN_DIGEST:
                entry = self._build_entry(score, user_id=effective_user_id)
                if entry:
                    qualified_entries.append(entry)

            elif label == "Stretch" and len(stretch_entries) < MAX_STRETCH_IN_DIGEST:
                if (score.total_score or 0) >= STRETCH_MIN_SCORE_IN_DIGEST:
                    entry = self._build_entry(score, user_id=effective_user_id)
                    if entry:
                        stretch_entries.append(entry)

        # Resolve channels
        channels = channels or self._load_user_channels(effective_user_id)

        payload = DigestPayload(
            period_start=period_start,
            period_end=now,
            generated_at=now,
            total_jobs_scored=len(scores),
            qualified_count=counts.get("Qualified", 0),
            stretch_count=counts.get("Stretch", 0),
            low_chance_count=counts.get("Low Chance", 0),
            blocked_count=counts.get("Blocked", 0),
            qualified_entries=qualified_entries,
            stretch_entries=stretch_entries,
            channel=channels[0] if channels else "console",
        )

        # Dispatch
        self._dispatch_console(payload)

        # Persist
        self._persist(payload, channels, user_id=effective_user_id)

        logger.info(
            "digest_generated",
            total=len(scores),
            qualified=payload.qualified_count,
            stretch=payload.stretch_count,
            period_hours=hours_back,
        )

        return payload

    def get_latest_digest(self, user_id: Optional[str] = None) -> Optional[Digest]:
        effective_user_id = user_id or self.user_id
        return (
            self.db.query(Digest)
            .filter(Digest.user_id == effective_user_id)
            .order_by(Digest.generated_at.desc())
            .first()
        )

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _build_entry(self, score: JobScore, user_id: str) -> Optional[DigestEntry]:
        job = (
            self.db.query(Job)
            .filter(
                Job.id == score.job_id,
                Job.owner_user_id == user_id,
            )
            .first()
        )
        if not job:
            return None

        explanation = score.explanation_json or {}
        return DigestEntry(
            job_id=job.id,
            title=job.title,
            company=job.company_name,
            location=job.location,
            apply_url=job.apply_url or job.source_url,
            classification=score.classification_label or "Unknown",
            overall_score=round(score.total_score or 0.0, 3),
            sponsorship_status=job.sponsorship_status or "unknown",
            sponsor_verdict=explanation.get("sponsor_verdict", ""),
            best_resume=score.recommended_resume_variant,
            top_reasons=explanation.get("top_reasons", [])[:3],
            red_flags=explanation.get("red_flags", [])[:2],
        )

    def _dispatch_console(self, payload: DigestPayload) -> None:
        logger.info(
            "JOB DIGEST",
            period=f"{payload.period_start.strftime('%Y-%m-%d %H:%M')} -> {payload.period_end.strftime('%Y-%m-%d %H:%M')}",
            total_scored=payload.total_jobs_scored,
            qualified=payload.qualified_count,
            stretch=payload.stretch_count,
            low_chance=payload.low_chance_count,
        )
        for entry in payload.qualified_entries:
            logger.info(
                "QUALIFIED",
                title=entry.title,
                company=entry.company,
                score=f"{entry.overall_score:.0%}",
                resume=entry.best_resume or "N/A",
                reasons=entry.top_reasons[:2],
            )
        for entry in payload.stretch_entries:
            logger.info(
                "STRETCH",
                title=entry.title,
                company=entry.company,
                score=f"{entry.overall_score:.0%}",
            )

    def _persist(self, payload: DigestPayload, channels: list[str], user_id: str) -> Digest:
        digest = Digest(
            id=str(uuid.uuid4()),
            user_id=user_id,
            period_start=payload.period_start,
            period_end=payload.period_end,
            generated_at=payload.generated_at,
            total_jobs=payload.total_jobs_scored,
            qualified_count=payload.qualified_count,
            stretch_count=payload.stretch_count,
            low_chance_count=payload.low_chance_count,
            blocked_count=payload.blocked_count,
            channels=channels,
            payload_json=payload.model_dump(mode="json"),
        )
        self.db.add(digest)
        self.db.commit()
        self.db.refresh(digest)
        return digest

    def _load_user_channels(self, user_id: str) -> list[str]:
        from infra.db.models.user import UserPreferences
        prefs = (
            self.db.query(UserPreferences)
            .filter(UserPreferences.user_id == user_id)
            .first()
        )
        if prefs and prefs.notification_channels:
            return prefs.notification_channels
        return get_settings().effective_notification_channels
