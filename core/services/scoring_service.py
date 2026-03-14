"""
Scoring Service — Phase 4.
Orchestrates scoring, routing, classification, and explanation.
Persists results to job_scores.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from core.schemas.scoring import (
    ScoringResult, ClassificationLabel, ExplanationPayload,
    SCORING_VERSION, CLASSIFIER_VERSION, SCORING_SCHEMA_VERSION,
)
from core.services.scoring_engine import (
    compute_eligibility, compute_tech_fit, compute_project_relevance,
    compute_risk_penalty, compute_overall_score,
)
from core.services.resume_router import ResumeRouter
from core.services.classifier import classify
from core.services.explanation_builder import build_explanation
from core.services.extraction_service import ExtractionService
from infra.db.models.job import Job
from infra.db.models.scoring import JobScore
from infra.db.models.user import UserPreferences as UserPreferencesModel
from infra.logging_config import get_logger

logger = get_logger(__name__)


class ScoringService:
    def __init__(self, db: Session):
        self.db = db

    def score_job(self, job_id: str, force: bool = False, user_id: Optional[str] = None) -> ScoringResult:
        """
        Score a job against user's resumes and preferences.

        Args:
            job_id: The job to score
            force: Re-score even if score exists

        Returns:
            ScoringResult
        """
        job = self.db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise ValueError(f"Job not found: {job_id}")
        effective_user_id = user_id or getattr(job, "owner_user_id", "default")
        if getattr(job, "owner_user_id", "default") != effective_user_id:
            raise ValueError(f"Job not found in user scope: {job_id}")

        # Check existing score
        existing = self._get_latest_score_record(job_id, effective_user_id)
        if existing and not force:
            logger.info("score_already_exists", job_id=job_id)
            return self._load_score(existing)

        # Get extraction — auto-extract if missing
        ext_svc = ExtractionService(self.db)
        extraction = ext_svc.get_extraction(job_id)
        if not extraction:
            logger.info("auto_extracting_before_score", job_id=job_id)
            extraction = ext_svc.extract_job(job_id)

        # Get preferences
        prefs = self._load_prefs(effective_user_id)

        # Resume routing
        router = ResumeRouter(self.db)
        route_scores, best_resume_id, best_resume_variant, best_resume_reason = router.route(
            extraction,
            user_id=effective_user_id,
        )

        # Get best resume features for tech_fit/eligibility
        best_features = self._get_best_resume_features(best_resume_id, effective_user_id)

        # Compute dimensions
        eligibility = compute_eligibility(extraction, best_features, prefs)
        tech_fit = compute_tech_fit(extraction, best_features)
        project_rel = compute_project_relevance(
            extraction,
            resume_variant=best_resume_variant or "swe",
            resume_domains=best_features.get("domains", []),
        )
        risk = compute_risk_penalty(extraction, eligibility)
        overall = compute_overall_score(eligibility, tech_fit, project_rel, risk)

        # Classification
        label, class_reason = classify(overall, eligibility, tech_fit, risk, extraction)

        # Worth applying
        worth_applying = label in (ClassificationLabel.QUALIFIED, ClassificationLabel.STRETCH)

        # Priority
        priority = {
            ClassificationLabel.QUALIFIED: "high",
            ClassificationLabel.STRETCH: "normal",
            ClassificationLabel.LOW_CHANCE: "low",
            ClassificationLabel.BLOCKED: "low",
        }[label]

        # Explanation
        explanation = build_explanation(
            classification=label,
            classification_reason=class_reason,
            overall_score=overall,
            eligibility=eligibility,
            tech_fit=tech_fit,
            project_relevance=project_rel,
            risk=risk,
            extraction=extraction,
            best_resume_variant=best_resume_variant,
            best_resume_reason=best_resume_reason,
        )

        result = ScoringResult(
            job_id=job_id,
            user_id=effective_user_id,
            classification=label,
            overall_score=overall,
            total_score=overall,
            worth_applying=worth_applying,
            priority=priority,
            eligibility=eligibility,
            tech_fit=tech_fit,
            project_relevance=project_rel,
            risk=risk,
            resume_routes=route_scores,
            best_resume_id=best_resume_id,
            best_resume_variant=best_resume_variant,
            explanation=explanation,
        )

        self._persist(job, result, best_resume_id, best_resume_variant, user_id=effective_user_id)

        logger.info(
            "scoring_complete",
            job_id=job_id,
            classification=label.value,
            overall_score=round(overall, 3),
            best_resume=best_resume_variant,
        )

        return result

    def get_score(self, job_id: str, user_id: Optional[str] = None) -> Optional[ScoringResult]:
        if user_id:
            effective_user_id = user_id
        else:
            job = self.db.query(Job).filter(Job.id == job_id).first()
            effective_user_id = getattr(job, "owner_user_id", "default") if job else "default"
        record = self._get_latest_score_record(job_id, effective_user_id)
        if not record:
            return None
        return self._load_score(record)

    def rescore_job(self, job_id: str, user_id: Optional[str] = None) -> ScoringResult:
        return self.score_job(job_id, force=True, user_id=user_id)

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _persist(
        self,
        job: Job,
        result: ScoringResult,
        best_resume_id: str | None,
        best_resume_variant: str | None,
        user_id: str,
    ) -> JobScore:
        # Replace existing score
        old = self._get_latest_score_record(job.id, user_id)
        if old:
            self.db.delete(old)
            self.db.flush()

        score = JobScore(
            id=str(uuid.uuid4()),
            job_id=job.id,
            user_id=user_id,
            resume_id=best_resume_id,
            schema_version=SCORING_SCHEMA_VERSION,
            scoring_version=SCORING_VERSION,
            classifier_version=CLASSIFIER_VERSION,
            total_score=result.overall_score,
            sponsorship_score=result.eligibility.sponsor_fit,
            skill_match_score=result.tech_fit.score,
            domain_match_score=result.tech_fit.domain_alignment,
            level_match_score=result.eligibility.level_fit,
            recency_score=0.0,  # placeholder
            recommended_resume_id=best_resume_id,
            recommended_resume_variant=best_resume_variant,
            worth_applying=result.worth_applying,
            priority=result.priority,
            classification_label=result.classification.value,
            eligibility_score=result.eligibility.score,
            tech_fit_score=result.tech_fit.score,
            project_relevance_score=result.project_relevance.score,
            risk_penalty=result.risk.penalty,
            resume_route_scores=[r.model_dump() for r in result.resume_routes],
            explanation_json=result.explanation.model_dump(),
            breakdown_json={
                "eligibility": result.eligibility.model_dump(),
                "tech_fit": result.tech_fit.model_dump(),
                "project_relevance": result.project_relevance.model_dump(),
                "risk": result.risk.model_dump(),
            },
            scored_at=result.scored_at,
        )
        self.db.add(score)
        self.db.commit()
        self.db.refresh(score)
        return score

    def _get_latest_score_record(self, job_id: str, user_id: str) -> Optional[JobScore]:
        return (
            self.db.query(JobScore)
            .filter(
                JobScore.job_id == job_id,
                JobScore.user_id == user_id,
            )
            .order_by(JobScore.scored_at.desc())
            .first()
        )

    def _load_score(self, record: JobScore) -> ScoringResult:
        """Reconstruct ScoringResult from DB record."""
        from core.schemas.scoring import (
            EligibilityScore, TechFitScore, ProjectRelevanceScore,
            RiskPenalty, ExplanationPayload,
        )
        breakdown = record.breakdown_json or {}
        explanation_data = record.explanation_json or {}

        try:
            eligibility = EligibilityScore(**breakdown.get("eligibility", {}))
        except Exception:
            eligibility = EligibilityScore(
                score=record.eligibility_score or 0.0,
                sponsor_fit=record.sponsorship_score or 0.0,
            )

        try:
            tech_fit = TechFitScore(**breakdown.get("tech_fit", {}))
        except Exception:
            tech_fit = TechFitScore(score=record.skill_match_score or 0.0)

        try:
            project_rel = ProjectRelevanceScore(**breakdown.get("project_relevance", {}))
        except Exception:
            project_rel = ProjectRelevanceScore(score=record.project_relevance_score or 0.0)

        try:
            risk = RiskPenalty(**breakdown.get("risk", {}))
        except Exception:
            risk = RiskPenalty(penalty=record.risk_penalty or 0.0)

        try:
            explanation = ExplanationPayload(**explanation_data)
        except Exception:
            explanation = ExplanationPayload(
                classification=ClassificationLabel(record.classification_label or "Low Chance"),
                classification_reason="",
                sponsor_verdict="Unknown",
                sponsor_confidence_pct=50,
            )

        label = ClassificationLabel(record.classification_label or "Low Chance")

        return ScoringResult(
            job_id=record.job_id,
            user_id=getattr(record, "user_id", "default"),
            classification=label,
            overall_score=record.total_score or 0.0,
            total_score=record.total_score or 0.0,
            worth_applying=record.worth_applying or False,
            priority=record.priority or "normal",
            eligibility=eligibility,
            tech_fit=tech_fit,
            project_relevance=project_rel,
            risk=risk,
            best_resume_id=record.recommended_resume_id,
            best_resume_variant=record.recommended_resume_variant,
            explanation=explanation,
            scored_at=record.scored_at or datetime.utcnow(),
        )

    def _load_prefs(self, user_id: str) -> "UserPreferences":
        from core.schemas.user import UserPreferences
        record = (
            self.db.query(UserPreferencesModel)
            .filter(UserPreferencesModel.user_id == user_id)
            .first()
        )
        if not record:
            return UserPreferences(user_id=user_id)
        return UserPreferences(
            user_id=record.user_id,
            require_sponsorship=record.require_sponsorship,
            visa_status=record.visa_status,
            target_job_types=record.target_job_types or ["intern", "new_grad"],
            target_domains=record.target_domains or ["swe", "ml", "data", "systems"],
            target_locations=record.target_locations or [],
            remote_ok=record.remote_ok,
            min_score_threshold=record.min_score_threshold or 0.4,
            blocked_companies=record.blocked_companies or [],
            blocked_keywords=record.blocked_keywords or [],
            notification_channels=record.notification_channels or ["console"],
            notify_above_score=record.notify_above_score or 0.6,
        )

    def _get_best_resume_features(self, resume_id: str | None, user_id: str) -> dict:
        if not resume_id:
            return {}
        from infra.db.models.resume import Resume
        resume = (
            self.db.query(Resume)
            .filter(
                Resume.id == resume_id,
                Resume.user_id == user_id,
            )
            .first()
        )
        if not resume:
            return {}
        if resume.features:
            f = resume.features
            return {
                "skills": f.skills or [],
                "languages": f.languages or [],
                "frameworks": f.frameworks or [],
                "domains": f.domains or [],
                "total_experience_years": f.total_experience_years,
                "education_level": f.education_level,
            }
        domain_map = {"ml": ["ml", "data"], "data": ["data"], "systems": ["systems"], "swe": ["swe"]}
        return {
            "skills": [], "languages": [], "frameworks": [],
            "domains": domain_map.get(resume.variant, ["swe"]),
            "total_experience_years": None, "education_level": None,
        }
