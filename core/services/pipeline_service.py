"""
Pipeline Orchestrator — Phase 6.

Ties together import → extract → score → notify into a single call.
Each stage is run defensively; errors are collected per-stage and
the pipeline continues to the next stage.
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from infra.logging_config import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Result / Status schemas
# ---------------------------------------------------------------------------

class PipelineResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    job_id: str
    stages_run: list[str]
    errors: dict[str, str]          # stage → error message
    final_classification: Optional[str]
    score_stale: bool


class PipelineStatus(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    job_id: str
    has_content: bool
    has_extraction: bool
    has_score: bool
    has_notification: bool
    pipeline_complete: bool
    score_stale: bool
    extraction_version: Optional[str]
    score_version: Optional[str]


# ---------------------------------------------------------------------------
# Service
# ---------------------------------------------------------------------------

class PipelineService:
    """
    Orchestrates the full job intelligence pipeline.

    Stages:
      1. extract  — run ExtractionService.extract_job
      2. score    — run ScoringService.score_job
      3. notify   — run NotificationService.notify_job
    """

    def run_full_pipeline(self, db: Session, job_id: str, user_id: str = "default") -> PipelineResult:
        """
        Run all stages: extract → score → notify.

        Any stage that raises is captured in errors; subsequent stages
        still attempt to run as long as their pre-condition is met.
        """
        stages_run: list[str] = []
        errors: dict[str, str] = {}
        final_classification: Optional[str] = None

        from infra.db.models.job import Job
        job = (
            db.query(Job)
            .filter(
                Job.id == job_id,
                Job.owner_user_id == user_id,
            )
            .first()
        )
        if not job:
            raise ValueError(f"Job not found: {job_id}")

        # Stage 1: extract
        extraction_ok = False
        try:
            from core.services.extraction_service import ExtractionService
            svc = ExtractionService(db)
            svc.extract_job(job_id, force=False)
            stages_run.append("extract")
            extraction_ok = True
            logger.info("pipeline_stage_complete", job_id=job_id, stage="extract")
        except Exception as exc:
            errors["extract"] = str(exc)
            logger.warning("pipeline_stage_failed", job_id=job_id, stage="extract", error=str(exc))

        # Stage 2: score (requires extraction to be present somehow)
        score_ok = False
        try:
            from core.services.scoring_service import ScoringService
            svc = ScoringService(db)
            result = svc.score_job(job_id, force=False, user_id=user_id)
            stages_run.append("score")
            score_ok = True
            final_classification = result.classification.value
            logger.info("pipeline_stage_complete", job_id=job_id, stage="score",
                        classification=final_classification)
        except Exception as exc:
            errors["score"] = str(exc)
            logger.warning("pipeline_stage_failed", job_id=job_id, stage="score", error=str(exc))

        # Stage 3: notify (only if we have a score)
        if score_ok:
            try:
                from core.services.notification_service import NotificationService
                svc = NotificationService(db)
                svc.notify_job(job_id, force=False, user_id=user_id)
                stages_run.append("notify")
                logger.info("pipeline_stage_complete", job_id=job_id, stage="notify")
            except Exception as exc:
                errors["notify"] = str(exc)
                logger.warning("pipeline_stage_failed", job_id=job_id, stage="notify", error=str(exc))

        score_stale = self._is_score_stale(db, job_id, user_id=user_id)

        return PipelineResult(
            job_id=job_id,
            stages_run=stages_run,
            errors=errors,
            final_classification=final_classification,
            score_stale=score_stale,
        )

    def run_extract_score_notify(self, db: Session, job_id: str, user_id: str = "default") -> PipelineResult:
        """Alias for run_full_pipeline — explicit name for the 3-stage flow."""
        return self.run_full_pipeline(db, job_id, user_id=user_id)

    def get_pipeline_status(self, db: Session, job_id: str, user_id: str = "default") -> PipelineStatus:
        """
        Return the current pipeline state for a job without running anything.
        """
        from infra.db.models.job import Job, JobRawContent, JobExtraction
        from infra.db.models.scoring import JobScore
        from infra.db.models.notification import Notification

        job = (
            db.query(Job)
            .filter(
                Job.id == job_id,
                Job.owner_user_id == user_id,
            )
            .first()
        )
        if not job:
            raise ValueError(f"Job not found: {job_id}")

        raw_content = db.query(JobRawContent).filter(JobRawContent.job_id == job_id).first()
        extraction = db.query(JobExtraction).filter(JobExtraction.job_id == job_id).first()
        score = (
            db.query(JobScore)
            .filter(
                JobScore.job_id == job_id,
                JobScore.user_id == user_id,
            )
            .order_by(JobScore.scored_at.desc())
            .first()
        )
        notification = (
            db.query(Notification)
            .filter(
                Notification.job_id == job_id,
                Notification.user_id == user_id,
            )
            .order_by(Notification.created_at.desc())
            .first()
        )

        has_content = raw_content is not None and bool(raw_content.raw_text)
        has_extraction = extraction is not None
        has_score = score is not None
        has_notification = notification is not None
        pipeline_complete = has_extraction and has_score and has_notification

        score_stale = self._is_score_stale(db, job_id, user_id=user_id)

        extraction_version = extraction.extractor_version if extraction else None
        score_version = score.scoring_version if score else None

        return PipelineStatus(
            job_id=job_id,
            has_content=has_content,
            has_extraction=has_extraction,
            has_score=has_score,
            has_notification=has_notification,
            pipeline_complete=pipeline_complete,
            score_stale=score_stale,
            extraction_version=extraction_version,
            score_version=score_version,
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _is_score_stale(self, db: Session, job_id: str, user_id: str = "default") -> bool:
        """
        Score is stale if extraction was updated AFTER the score was created.
        """
        from infra.db.models.job import JobExtraction
        from infra.db.models.scoring import JobScore

        extraction = db.query(JobExtraction).filter(JobExtraction.job_id == job_id).first()
        score = (
            db.query(JobScore)
            .filter(
                JobScore.job_id == job_id,
                JobScore.user_id == user_id,
            )
            .order_by(JobScore.scored_at.desc())
            .first()
        )

        if not extraction or not score:
            return False

        # extraction.extracted_at vs score.scored_at
        extraction_time = extraction.extracted_at
        score_time = score.scored_at

        if extraction_time and score_time:
            return extraction_time > score_time

        return False
