"""Notification and digest API routes — Phase 5."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from apps.api.dependencies import get_session, get_user_scope
from core.services.notification_service import NotificationService
from core.services.digest_service import DigestService
from core.services.user_scope import UserScope

router = APIRouter()


@router.get("", summary="List notifications")
def list_notifications(
    state: Optional[str] = Query(None, description="pending|sent|skipped|failed"),
    limit: int = Query(50, le=200),
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """List recent notifications."""
    svc = NotificationService(db, user_id=user_scope.user_id)
    notifs = svc.get_notifications(limit=limit, state=state, user_id=user_scope.user_id)
    return {
        "total": len(notifs),
        "user_scope": user_scope.user_id,
        "items": [
            {
                "id": n.id,
                "job_id": n.job_id,
                "channel": n.channel,
                "mode": getattr(n, "mode", "realtime"),
                "state": getattr(n, "state", "sent"),
                "title": n.title,
                "company": n.company,
                "total_score": n.total_score,
                "classification": (n.score_snapshot or {}).get("classification") if hasattr(n, "score_snapshot") else None,
                "sent_at": n.sent_at,
                "created_at": n.created_at,
            }
            for n in notifs
        ],
    }


@router.get("/latest", summary="Get latest notification")
def get_latest_notification(
    job_id: Optional[str] = Query(None),
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """Get the most recent notification, optionally filtered by job."""
    svc = NotificationService(db, user_id=user_scope.user_id)
    if job_id:
        notif = svc.get_latest_notification(job_id, user_id=user_scope.user_id)
        if not notif:
            raise HTTPException(status_code=404, detail="No notification found for this job")
        return {
            "id": notif.id, "job_id": notif.job_id, "channel": notif.channel,
            "state": getattr(notif, "state", "sent"), "title": notif.title,
            "total_score": notif.total_score, "sent_at": notif.sent_at,
            "created_at": notif.created_at,
        }
    notifs = svc.get_notifications(limit=1, user_id=user_scope.user_id)
    if not notifs:
        raise HTTPException(status_code=404, detail="No notifications found")
    n = notifs[0]
    return {
        "id": n.id, "job_id": n.job_id, "channel": n.channel,
        "state": getattr(n, "state", "sent"), "title": n.title,
        "total_score": n.total_score, "sent_at": n.sent_at, "created_at": n.created_at,
    }


@router.post("/test", summary="Send a test console notification")
def send_test_notification(db: Session = Depends(get_session)):
    """Send a test notification to confirm the console channel works."""
    from infra.logging_config import get_logger
    logger = get_logger(__name__)
    logger.info("TEST NOTIFICATION — JobRadar notification system is working")
    return {"status": "sent", "channel": "console", "message": "Test notification sent to console"}


@router.get("/digests/latest", summary="Get latest digest")
def get_latest_digest(
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """Get the most recently generated digest."""
    svc = DigestService(db, user_id=user_scope.user_id)
    digest = svc.get_latest_digest(user_id=user_scope.user_id)
    if not digest:
        raise HTTPException(status_code=404, detail="No digests generated yet. Run POST /digests/generate.")
    return {
        "id": digest.id,
        "period_start": digest.period_start,
        "period_end": digest.period_end,
        "generated_at": digest.generated_at,
        "total_jobs": digest.total_jobs,
        "qualified_count": digest.qualified_count,
        "stretch_count": digest.stretch_count,
        "low_chance_count": digest.low_chance_count,
        "channels": digest.channels,
        "payload": digest.payload_json,
        "user_scope": user_scope.user_id,
    }


@router.post("/digests/generate", summary="Generate a digest now")
def generate_digest(
    hours_back: int = Query(24, ge=1, le=168, description="Look back window in hours"),
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """Manually trigger digest generation."""
    svc = DigestService(db, user_id=user_scope.user_id)
    payload = svc.generate_digest(hours_back=hours_back, user_id=user_scope.user_id)
    return {
        "status": "generated",
        "period_start": payload.period_start,
        "period_end": payload.period_end,
        "total_jobs_scored": payload.total_jobs_scored,
        "qualified_count": payload.qualified_count,
        "stretch_count": payload.stretch_count,
        "qualified_entries": [e.model_dump() for e in payload.qualified_entries],
        "stretch_entries": [e.model_dump() for e in payload.stretch_entries],
        "user_scope": user_scope.user_id,
    }
