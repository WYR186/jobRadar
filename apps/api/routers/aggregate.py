"""
Aggregate API routes — Phase 6.

Provides cross-model read views and pipeline trigger endpoints.

Routes:
  GET  /aggregate/jobs/{job_id}              → JobDetailAggregate
  GET  /aggregate/jobs/{job_id}/decision     → DecisionSummary
  GET  /aggregate/digest                     → DigestSummary
  GET  /aggregate/feedback/summary           → FeedbackSummary
  POST /aggregate/jobs/{job_id}/pipeline     → PipelineResult (triggers full pipeline)
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from apps.api.dependencies import get_session, get_user_scope
from core.services.aggregate_service import AggregateService
from core.services.pipeline_service import PipelineService
from core.services.user_scope import UserScope

router = APIRouter()


@router.get("/jobs/{job_id}", summary="Full job detail aggregate")
def get_job_detail(
    job_id: str,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """
    Return job + extraction + score + latest notification + pipeline status
    in a single response.

    Missing extraction / score / notification are returned as null.
    """
    svc = AggregateService()
    try:
        result = svc.get_job_detail(db, job_id, user_id=user_scope.user_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return result.model_dump()


@router.get("/jobs/{job_id}/decision", summary="Decision support summary")
def get_decision_summary(
    job_id: str,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """
    Compact decision-support view for a single job.

    Returns the most actionable fields: classification, eligibility,
    tech fit, sponsor fit, explanation summary, and resume variant.
    Returns sensible defaults (not 404) when job has no score yet.
    """
    svc = AggregateService()
    try:
        result = svc.get_decision_summary(db, job_id, user_id=user_scope.user_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return result.model_dump()


@router.get("/digest", summary="Digest summary of top scored jobs")
def get_digest_summary(
    limit: int = Query(20, ge=1, le=100, description="Max jobs to include"),
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """
    Return a digest view of the top scored jobs ordered by total_score.

    Includes per-job DecisionSummary entries and aggregate counts by
    classification label.
    """
    svc = AggregateService()
    result = svc.get_digest_summary(db, limit=limit, user_id=user_scope.user_id)
    return result.model_dump()


@router.get("/feedback/summary", summary="Feedback funnel summary")
def get_feedback_summary(
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """
    Return aggregated feedback funnel counts and conversion rates.

    Stages: applied → oa_received → phone_screen → interview →
            final_round → offer | rejected | withdrawn
    """
    svc = AggregateService()
    result = svc.get_feedback_summary(db, user_id=user_scope.user_id)
    return result.model_dump()


@router.post("/jobs/{job_id}/pipeline", summary="Run full pipeline for a job")
def run_pipeline(
    job_id: str,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """
    Trigger the full extract → score → notify pipeline for a job.

    Each stage is run defensively; errors per stage are returned in the
    `errors` field rather than aborting the request.

    Returns PipelineResult with stages_run, per-stage errors,
    final_classification, and score_stale flag.
    """
    svc = PipelineService()
    try:
        result = svc.run_full_pipeline(db, job_id, user_id=user_scope.user_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return result.model_dump()
