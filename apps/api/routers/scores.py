"""Score-related API routes — Phase 4."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from apps.api.dependencies import get_session, get_user_scope
from core.services.scoring_service import ScoringService
from core.services.user_scope import UserScope
from infra.db.models.job import Job

router = APIRouter()


@router.post("/{job_id}/score", summary="Score a job")
def score_job(
    job_id: str,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """
    Run the scoring pipeline on a job.
    Auto-extracts first if no extraction exists.
    Returns: ScoringResult with classification, explanation, resume routing.
    """
    job = (
        db.query(Job)
        .filter(Job.id == job_id, Job.owner_user_id == user_scope.user_id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    svc = ScoringService(db)
    try:
        result = svc.score_job(job_id, force=False, user_id=user_scope.user_id)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return _serialize(result)


@router.get("/{job_id}/score", summary="Get scoring result")
def get_score(
    job_id: str,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """Retrieve latest score. 404 if not yet scored."""
    job = (
        db.query(Job)
        .filter(Job.id == job_id, Job.owner_user_id == user_scope.user_id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    svc = ScoringService(db)
    result = svc.get_score(job_id, user_id=user_scope.user_id)
    if not result:
        raise HTTPException(status_code=404, detail="No score found. Run POST /jobs/{id}/score first.")
    return _serialize(result)


@router.post("/{job_id}/rescore", summary="Force re-score")
def rescore_job(
    job_id: str,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """Force re-run scoring, replacing existing result."""
    job = (
        db.query(Job)
        .filter(Job.id == job_id, Job.owner_user_id == user_scope.user_id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    svc = ScoringService(db)
    try:
        result = svc.rescore_job(job_id, user_id=user_scope.user_id)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return {**_serialize(result), "_rescored": True}


@router.get("/{job_id}/decision", summary="Get decision-support view")
def get_decision(
    job_id: str,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """
    Decision-support view — optimized for quick apply/skip decisions.
    Returns the most actionable information in a compact format.
    """
    job = (
        db.query(Job)
        .filter(Job.id == job_id, Job.owner_user_id == user_scope.user_id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    svc = ScoringService(db)
    result = svc.get_score(job_id, user_id=user_scope.user_id)
    if not result:
        raise HTTPException(status_code=404, detail="Not yet scored. Run POST /jobs/{id}/score first.")

    exp = result.explanation
    return {
        "job_id": job_id,
        "title": job.title,
        "company": job.company_name,
        "apply_url": job.apply_url,

        # The decision
        "classification": result.classification.value,
        "worth_applying": result.worth_applying,
        "overall_score": round(result.overall_score, 3),
        "priority": result.priority,

        # Sponsor (most critical for F1-OPT)
        "sponsor_verdict": exp.sponsor_verdict,
        "sponsor_confidence_pct": exp.sponsor_confidence_pct,

        # Why / why not
        "top_reasons": exp.top_reasons,
        "missing_skills": exp.missing_skills,
        "red_flags": exp.red_flags,

        # Resume routing
        "use_resume": exp.best_resume_variant,
        "resume_reason": exp.best_resume_reason,

        # Cautions
        "caution_notes": exp.caution_notes,

        # Scored at
        "scored_at": result.scored_at,
    }


def _serialize(result) -> dict:
    return {
        "job_id": result.job_id,
        "schema_version": result.schema_version,
        "scoring_version": result.scoring_version,
        "classifier_version": result.classifier_version,
        "scored_at": result.scored_at,

        # Core decision
        "classification": result.classification.value,
        "overall_score": round(result.overall_score, 3),
        "worth_applying": result.worth_applying,
        "priority": result.priority,

        # Dimensions
        "dimensions": {
            "eligibility": {
                "score": result.eligibility.score,
                "sponsor_fit": result.eligibility.sponsor_fit,
                "level_fit": result.eligibility.level_fit,
                "experience_fit": result.eligibility.experience_fit,
                "education_fit": result.eligibility.education_fit,
                "is_hard_blocked": result.eligibility.is_hard_blocked,
                "hard_block_reason": result.eligibility.hard_block_reason,
                "sponsor_reason": result.eligibility.sponsor_reason,
            },
            "tech_fit": {
                "score": result.tech_fit.score,
                "required_skills_coverage": result.tech_fit.required_skills_coverage,
                "preferred_skills_overlap": result.tech_fit.preferred_skills_overlap,
                "domain_alignment": result.tech_fit.domain_alignment,
                "matched_required": result.tech_fit.matched_required,
                "missed_required": result.tech_fit.missed_required,
            },
            "project_relevance": {
                "score": result.project_relevance.score,
                "variant_alignment": result.project_relevance.variant_alignment,
                "reason": result.project_relevance.reason,
            },
            "risk": {
                "penalty": result.risk.penalty,
                "reasons": result.risk.reasons,
            },
        },

        # Resume routing
        "resume_routing": {
            "best_resume_variant": result.best_resume_variant,
            "best_resume_id": result.best_resume_id,
            "routes": [
                {
                    "variant": r.resume_variant,
                    "score": r.overall_route_score,
                    "reasoning": r.reasoning,
                }
                for r in (result.resume_routes or [])
            ],
        },

        # Explanation
        "explanation": result.explanation.model_dump(),
    }
