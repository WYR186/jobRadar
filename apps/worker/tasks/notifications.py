"""
Notification and scheduling tasks — Phase 5.

Tasks:
  - notify_job: send notification for a single job
  - scan_and_notify: scan recent scored jobs and notify eligible ones
  - generate_digest: generate + dispatch periodic digest
  - cleanup_old_notifications: prune old records (placeholder)
"""
from apps.worker.main import celery_app
from infra.logging_config import get_logger

logger = get_logger(__name__)


@celery_app.task(name="notifications.notify_job")
def notify_job(job_id: str, user_id: str = "default") -> dict:
    """Send notification for a single scored job."""
    logger.info("notify_job called", job_id=job_id)
    try:
        from infra.db.session import SessionLocal
        from core.services.notification_service import NotificationService

        db = SessionLocal()
        try:
            svc = NotificationService(db, user_id=user_id)
            return svc.notify_job(job_id, user_id=user_id)
        finally:
            db.close()
    except Exception as e:
        logger.error("notify_job_failed", job_id=job_id, error=str(e))
        return {"status": "error", "job_id": job_id, "error": str(e)}


@celery_app.task(name="notifications.scan_and_notify")
def scan_and_notify(hours_back: int = 1) -> dict:
    """
    Scan recently scored jobs and send notifications for eligible ones.
    Run this on a schedule (e.g. every 30 minutes).
    """
    logger.info("scan_and_notify called", hours_back=hours_back)
    try:
        from datetime import datetime, timedelta
        from infra.db.session import SessionLocal
        from infra.db.models.scoring import JobScore
        from core.services.notification_service import NotificationService

        db = SessionLocal()
        try:
            since = datetime.utcnow() - timedelta(hours=hours_back)
            scores = (
                db.query(JobScore)
                .filter(JobScore.scored_at >= since)
                .all()
            )

            svc = NotificationService(db)
            results = []
            for score in scores:
                result = svc.notify_job(score.job_id, user_id=getattr(score, "user_id", "default"))
                results.append({"job_id": score.job_id, "status": result.get("status")})

            sent = sum(1 for r in results if r["status"] == "sent")
            skipped = sum(1 for r in results if r["status"] == "skipped")
            return {"status": "complete", "total": len(results), "sent": sent, "skipped": skipped}
        finally:
            db.close()
    except Exception as e:
        logger.error("scan_and_notify_failed", error=str(e))
        return {"status": "error", "error": str(e)}


@celery_app.task(name="notifications.generate_digest")
def generate_digest(hours_back: int = 24, user_id: str = "default") -> dict:
    """Generate and dispatch a digest. Run daily (e.g. 8am)."""
    logger.info("generate_digest called", hours_back=hours_back)
    try:
        from infra.db.session import SessionLocal
        from core.services.digest_service import DigestService

        db = SessionLocal()
        try:
            svc = DigestService(db, user_id=user_id)
            payload = svc.generate_digest(hours_back=hours_back, user_id=user_id)
            return {
                "status": "generated",
                "total_jobs": payload.total_jobs_scored,
                "qualified": payload.qualified_count,
                "stretch": payload.stretch_count,
                "user_scope": user_id,
            }
        finally:
            db.close()
    except Exception as e:
        logger.error("generate_digest_failed", error=str(e))
        return {"status": "error", "error": str(e)}


@celery_app.task(name="notifications.cleanup_old_notifications")
def cleanup_old_notifications(days_older_than: int = 30) -> dict:
    """Prune old notification records. Placeholder — implement in Phase 6."""
    logger.info("cleanup_old_notifications called", days_older_than=days_older_than)
    # TODO Phase 6: DELETE FROM notifications WHERE created_at < now - interval
    return {"status": "placeholder", "days_older_than": days_older_than}
