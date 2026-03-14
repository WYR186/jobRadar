"""
State Guards — Phase 6.

Reusable guard functions for API routers and service methods.
Guards raise HTTP 422 on constraint violations so that routers stay thin.
"""
from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy.orm import Session

from infra.logging_config import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Legal feedback stage transitions
# ---------------------------------------------------------------------------

_LEGAL_TRANSITIONS: dict[str, set[str]] = {
    "applied": {"oa_received", "phone_screen", "rejected", "withdrawn"},
    "oa_received": {"phone_screen", "rejected", "withdrawn"},
    "phone_screen": {"interview", "rejected", "withdrawn"},
    "interview": {"final_round", "rejected", "withdrawn"},
    "final_round": {"offer", "rejected", "withdrawn"},
}


# ---------------------------------------------------------------------------
# Guards
# ---------------------------------------------------------------------------

def require_extraction(db: Session, job_id: str) -> None:
    """
    Raise HTTP 422 if no extraction record exists for the given job.

    Intended to be called from route handlers before operations that
    depend on extracted JD data (e.g. scoring).
    """
    from infra.db.models.job import JobExtraction

    extraction = db.query(JobExtraction).filter(JobExtraction.job_id == job_id).first()
    if not extraction:
        logger.warning("guard_extraction_missing", job_id=job_id)
        raise HTTPException(
            status_code=422,
            detail=(
                f"No extraction found for job {job_id}. "
                "Run POST /jobs/{job_id}/extract first."
            ),
        )


def require_score(db: Session, job_id: str) -> None:
    """
    Raise HTTP 422 if no score record exists for the given job.

    Intended to be called from route handlers before operations that
    depend on score data (e.g. notifications, aggregate decision view).
    """
    from infra.db.models.scoring import JobScore

    score = (
        db.query(JobScore)
        .filter(JobScore.job_id == job_id)
        .order_by(JobScore.scored_at.desc())
        .first()
    )
    if not score:
        logger.warning("guard_score_missing", job_id=job_id)
        raise HTTPException(
            status_code=422,
            detail=(
                f"No score found for job {job_id}. "
                "Run POST /jobs/{job_id}/score first."
            ),
        )


def check_score_stale(db: Session, job_id: str) -> bool:
    """
    Return True if the job's score is stale relative to its extraction.

    Staleness: extraction.extracted_at > score.scored_at
    Returns False (not stale) if either record is missing.
    """
    from infra.db.models.job import JobExtraction
    from infra.db.models.scoring import JobScore

    extraction = db.query(JobExtraction).filter(JobExtraction.job_id == job_id).first()
    score = (
        db.query(JobScore)
        .filter(JobScore.job_id == job_id)
        .order_by(JobScore.scored_at.desc())
        .first()
    )

    if not extraction or not score:
        return False

    if extraction.extracted_at and score.scored_at:
        return extraction.extracted_at > score.scored_at

    return False


def validate_feedback_transition(current_stage: str, new_stage: str) -> None:
    """
    Raise HTTP 422 if transitioning from current_stage → new_stage is illegal.

    Legal transitions are defined in _LEGAL_TRANSITIONS. If current_stage is
    not in the transition map (e.g. terminal states like offer/rejected), all
    transitions from it are considered illegal.

    Args:
        current_stage: The stage the job is currently at (e.g. "applied")
        new_stage: The requested next stage (e.g. "oa_received")

    Raises:
        HTTPException(422): If the transition is not permitted.
    """
    allowed = _LEGAL_TRANSITIONS.get(current_stage, set())
    if new_stage not in allowed:
        logger.warning(
            "illegal_feedback_transition",
            current=current_stage,
            requested=new_stage,
            allowed=sorted(allowed),
        )
        raise HTTPException(
            status_code=422,
            detail=(
                f"Illegal stage transition: {current_stage!r} → {new_stage!r}. "
                f"Allowed from {current_stage!r}: {sorted(allowed) or 'none (terminal state)'}."
            ),
        )
