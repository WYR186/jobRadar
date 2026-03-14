"""Scoring tasks — score jobs against user preferences and resumes."""
from apps.worker.main import celery_app
from infra.logging_config import get_logger

logger = get_logger(__name__)


@celery_app.task(name="scoring.score_job")
def score_job(job_id: str, user_id: str = "default") -> dict:
    """Score a job for a user."""
    logger.info("score_job called", job_id=job_id, user_id=user_id)
    try:
        from infra.db.session import SessionLocal
        from core.services.scoring_service import ScoringService

        db = SessionLocal()
        try:
            svc = ScoringService(db)
            result = svc.score_job(job_id, force=False, user_id=user_id)
            return {
                "job_id": job_id,
                "status": "scored",
                "classification": result.classification.value,
                "overall_score": round(result.overall_score, 3),
                "best_resume": result.best_resume_variant,
                "worth_applying": result.worth_applying,
            }
        finally:
            db.close()
    except Exception as e:
        logger.error("score_job_failed", job_id=job_id, error=str(e))
        return {"job_id": job_id, "status": "error", "error": str(e)}
