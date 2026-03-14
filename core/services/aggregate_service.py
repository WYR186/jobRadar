"""
Aggregate Service — Phase 6.

Provides multi-model read aggregates for the API layer.
All methods gracefully handle missing extractions/scores (returning None).
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from core.services.pipeline_service import PipelineService, PipelineStatus
from infra.logging_config import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Aggregate schemas
# ---------------------------------------------------------------------------

class JobDetailAggregate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    job: dict
    extraction: Optional[dict]
    score: Optional[dict]
    latest_notification: Optional[dict]
    pipeline_status: PipelineStatus
    score_stale: bool


class DecisionSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    job_id: str
    title: str
    company: str
    classification: Optional[str]
    eligibility_score: Optional[float]
    tech_fit_score: Optional[float]
    sponsor_fit: Optional[float]
    explanation_summary: str
    recommended_resume_variant: Optional[str]
    apply_recommended: bool


class DigestSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    generated_at: datetime
    jobs: list[DecisionSummary]
    qualified_count: int
    stretch_count: int
    low_chance_count: int
    blocked_count: int


class FeedbackSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    total_applied: int
    total_oa: int
    total_phone_screen: int
    total_interview: int
    total_final_round: int
    total_offers: int
    total_rejected: int
    total_withdrawn: int
    conversion_rates: dict[str, float]   # stage → rate (0.0–1.0)


# ---------------------------------------------------------------------------
# Service
# ---------------------------------------------------------------------------

class AggregateService:
    """Read-only aggregate views over multiple domain models."""

    def get_job_detail(self, db: Session, job_id: str, user_id: str = "default") -> JobDetailAggregate:
        """
        Full job detail — job + extraction + score + latest notification
        + pipeline status.

        Missing extraction / score / notification are returned as None.
        """
        from infra.db.models.job import Job, JobExtraction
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

        pipeline_svc = PipelineService()
        pipeline_status = pipeline_svc.get_pipeline_status(db, job_id, user_id=user_id)
        score_stale = pipeline_status.score_stale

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

        return JobDetailAggregate(
            job=_serialize_job(job),
            extraction=_serialize_extraction(extraction) if extraction else None,
            score=_serialize_score(score) if score else None,
            latest_notification=_serialize_notification(notification) if notification else None,
            pipeline_status=pipeline_status,
            score_stale=score_stale,
        )

    def get_decision_summary(self, db: Session, job_id: str, user_id: str = "default") -> DecisionSummary:
        """
        Compact decision-support view for a single job.

        Returns sensible defaults when score is missing rather than raising.
        """
        from infra.db.models.job import Job
        from infra.db.models.scoring import JobScore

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

        score = (
            db.query(JobScore)
            .filter(
                JobScore.job_id == job_id,
                JobScore.user_id == user_id,
            )
            .order_by(JobScore.scored_at.desc())
            .first()
        )

        classification = None
        eligibility_score = None
        tech_fit_score = None
        sponsor_fit = None
        explanation_summary = "Not yet scored."
        recommended_resume_variant = None
        apply_recommended = False

        if score:
            classification = score.classification_label
            eligibility_score = score.eligibility_score
            tech_fit_score = score.tech_fit_score
            # sponsor_fit lives inside breakdown_json.eligibility.sponsor_fit
            breakdown = score.breakdown_json or {}
            eligibility_breakdown = breakdown.get("eligibility", {})
            sponsor_fit = eligibility_breakdown.get("sponsor_fit")

            # Build a short explanation summary from explanation_json
            explanation_json = score.explanation_json or {}
            top_reasons = explanation_json.get("top_reasons", [])
            class_reason = explanation_json.get("classification_reason", "")
            if top_reasons:
                explanation_summary = "; ".join(top_reasons[:2])
            elif class_reason:
                explanation_summary = class_reason
            else:
                explanation_summary = f"Classification: {classification}"

            recommended_resume_variant = score.recommended_resume_variant
            apply_recommended = score.worth_applying or False

        return DecisionSummary(
            job_id=job_id,
            title=job.title,
            company=job.company_name,
            classification=classification,
            eligibility_score=eligibility_score,
            tech_fit_score=tech_fit_score,
            sponsor_fit=sponsor_fit,
            explanation_summary=explanation_summary,
            recommended_resume_variant=recommended_resume_variant,
            apply_recommended=apply_recommended,
        )

    def get_digest_summary(self, db: Session, limit: int = 20, user_id: str = "default") -> DigestSummary:
        """
        Digest view: the top {limit} scored jobs with decision summaries.

        Jobs are ordered by total_score descending.
        """
        from infra.db.models.job import Job
        from infra.db.models.scoring import JobScore

        scores = (
            db.query(JobScore)
            .filter(JobScore.user_id == user_id)
            .order_by(JobScore.total_score.desc())
            .limit(limit)
            .all()
        )

        job_ids = [s.job_id for s in scores]
        jobs_map: dict[str, Job] = {}
        if job_ids:
            jobs_list = (
                db.query(Job)
                .filter(
                    Job.id.in_(job_ids),
                    Job.owner_user_id == user_id,
                )
                .all()
            )
            jobs_map = {j.id: j for j in jobs_list}

        decisions: list[DecisionSummary] = []
        qualified_count = stretch_count = low_chance_count = blocked_count = 0

        for score in scores:
            job = jobs_map.get(score.job_id)
            if not job:
                continue

            classification = score.classification_label or "Low Chance"
            if classification == "Qualified":
                qualified_count += 1
            elif classification == "Stretch":
                stretch_count += 1
            elif classification == "Blocked":
                blocked_count += 1
            else:
                low_chance_count += 1

            breakdown = score.breakdown_json or {}
            eligibility_breakdown = breakdown.get("eligibility", {})
            sponsor_fit = eligibility_breakdown.get("sponsor_fit")
            explanation_json = score.explanation_json or {}
            top_reasons = explanation_json.get("top_reasons", [])
            class_reason = explanation_json.get("classification_reason", "")
            if top_reasons:
                explanation_summary = "; ".join(top_reasons[:2])
            elif class_reason:
                explanation_summary = class_reason
            else:
                explanation_summary = f"Classification: {classification}"

            decisions.append(DecisionSummary(
                job_id=score.job_id,
                title=job.title,
                company=job.company_name,
                classification=classification,
                eligibility_score=score.eligibility_score,
                tech_fit_score=score.tech_fit_score,
                sponsor_fit=sponsor_fit,
                explanation_summary=explanation_summary,
                recommended_resume_variant=score.recommended_resume_variant,
                apply_recommended=score.worth_applying or False,
            ))

        return DigestSummary(
            generated_at=datetime.utcnow(),
            jobs=decisions,
            qualified_count=qualified_count,
            stretch_count=stretch_count,
            low_chance_count=low_chance_count,
            blocked_count=blocked_count,
        )

    def get_feedback_summary(self, db: Session, user_id: str = "default") -> FeedbackSummary:
        """
        Application funnel summary across all feedback events.

        Computes conversion rates between adjacent funnel stages.
        """
        from infra.db.models.user import FeedbackEvent
        from sqlalchemy import func

        results = (
            db.query(FeedbackEvent.action, func.count(FeedbackEvent.id))
            .filter(FeedbackEvent.user_id == user_id)
            .group_by(FeedbackEvent.action)
            .all()
        )
        counts: dict[str, int] = {action: cnt for action, cnt in results}

        total_applied = counts.get("applied", 0)
        total_oa = counts.get("oa_received", 0)
        total_phone_screen = counts.get("phone_screen", 0)
        total_interview = counts.get("interview", 0)
        total_final_round = counts.get("final_round", 0)
        total_offers = counts.get("offer", 0)
        total_rejected = counts.get("rejected", 0)
        total_withdrawn = counts.get("withdrawn", 0)

        def _rate(numerator: int, denominator: int) -> float:
            if denominator == 0:
                return 0.0
            return round(numerator / denominator, 4)

        conversion_rates = {
            "applied_to_oa": _rate(total_oa, total_applied),
            "oa_to_phone_screen": _rate(total_phone_screen, total_oa),
            "phone_screen_to_interview": _rate(total_interview, total_phone_screen),
            "interview_to_final_round": _rate(total_final_round, total_interview),
            "final_round_to_offer": _rate(total_offers, total_final_round),
            "applied_to_offer": _rate(total_offers, total_applied),
        }

        return FeedbackSummary(
            total_applied=total_applied,
            total_oa=total_oa,
            total_phone_screen=total_phone_screen,
            total_interview=total_interview,
            total_final_round=total_final_round,
            total_offers=total_offers,
            total_rejected=total_rejected,
            total_withdrawn=total_withdrawn,
            conversion_rates=conversion_rates,
        )


# ---------------------------------------------------------------------------
# Serialization helpers (private)
# ---------------------------------------------------------------------------

def _serialize_job(job) -> dict:
    return {
        "id": job.id,
        "owner_user_id": getattr(job, "owner_user_id", "default"),
        "title": job.title,
        "company": job.company_name,
        "location": job.location,
        "remote": job.remote,
        "job_type": job.job_type,
        "level": job.level,
        "sponsorship_status": job.sponsorship_status,
        "source": job.source,
        "source_url": job.source_url,
        "apply_url": job.apply_url,
        "tech_stack": job.tech_stack,
        "domains": job.domains,
        "posted_at": job.posted_at.isoformat() if job.posted_at else None,
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "updated_at": job.updated_at.isoformat() if job.updated_at else None,
    }


def _serialize_extraction(extraction) -> dict:
    return {
        "id": extraction.id,
        "job_id": extraction.job_id,
        "schema_version": extraction.schema_version,
        "extractor_version": extraction.extractor_version,
        "pipeline_version": extraction.pipeline_version,
        "extraction_method": extraction.extraction_method,
        "sponsorship_status": extraction.sponsorship_status,
        "sponsorship_confidence": extraction.sponsorship_confidence,
        "sponsorship_notes": extraction.sponsorship_notes,
        "tech_stack": extraction.tech_stack,
        "domains": extraction.domains,
        "required_skills": extraction.required_skills,
        "preferred_skills": extraction.preferred_skills,
        "min_experience_years": extraction.min_experience_years,
        "summary": extraction.summary,
        "job_family": extraction.job_family,
        "red_flags": extraction.red_flags,
        "realism_notes": extraction.realism_notes,
        "work_auth_signals": extraction.work_auth_signals,
        "signal_types": extraction.signal_types,
        "extracted_at": extraction.extracted_at.isoformat() if extraction.extracted_at else None,
    }


def _serialize_score(score) -> dict:
    return {
        "id": score.id,
        "job_id": score.job_id,
        "user_id": getattr(score, "user_id", "default"),
        "schema_version": score.schema_version,
        "scoring_version": score.scoring_version,
        "classification_label": score.classification_label,
        "total_score": score.total_score,
        "eligibility_score": score.eligibility_score,
        "tech_fit_score": score.tech_fit_score,
        "project_relevance_score": score.project_relevance_score,
        "risk_penalty": score.risk_penalty,
        "worth_applying": score.worth_applying,
        "priority": score.priority,
        "recommended_resume_variant": score.recommended_resume_variant,
        "explanation_json": score.explanation_json,
        "breakdown_json": score.breakdown_json,
        "scored_at": score.scored_at.isoformat() if score.scored_at else None,
    }


def _serialize_notification(notification) -> dict:
    return {
        "id": notification.id,
        "job_id": notification.job_id,
        "user_id": getattr(notification, "user_id", "default"),
        "channel": notification.channel,
        "mode": getattr(notification, "mode", "realtime"),
        "state": getattr(notification, "state", "sent"),
        "title": notification.title,
        "company": notification.company,
        "total_score": notification.total_score,
        "score_snapshot": getattr(notification, "score_snapshot", None),
        "sent_at": notification.sent_at.isoformat() if notification.sent_at else None,
        "created_at": notification.created_at.isoformat() if notification.created_at else None,
    }
