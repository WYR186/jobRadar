"""Feedback events API routes — Phase 5."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from apps.api.dependencies import get_session, get_user_scope
from core.schemas.notification import FeedbackEventRecord
from core.services.user_scope import UserScope
from core.services.feedback_service import FeedbackService, VALID_EVENT_TYPES

router = APIRouter()


class FeedbackRequest(BaseModel):
    event_type: str
    resume_used: Optional[str] = None
    notes: Optional[str] = None
    metadata: dict = {}


@router.post("/{job_id}/feedback", summary="Record feedback event for a job")
def record_feedback(
    job_id: str,
    req: FeedbackRequest,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """
    Record a feedback event for a job.

    event_type options: applied | skipped | bookmarked | oa_received |
    phone_screen | interview | final_round | rejected | offer | withdrawn
    """
    if req.event_type not in VALID_EVENT_TYPES:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid event_type. Valid: {sorted(VALID_EVENT_TYPES)}"
        )

    svc = FeedbackService(db)
    event = FeedbackEventRecord(
        job_id=job_id,
        user_id=user_scope.user_id,
        event_type=req.event_type,
        resume_used=req.resume_used,
        notes=req.notes,
        metadata=req.metadata,
    )

    try:
        record = svc.record(event)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    return {
        "event_id": record.id,
        "job_id": record.job_id,
        "event_type": record.action,
        "stage": getattr(record, "stage", record.action),
        "score_snapshot": getattr(record, "score_snapshot", None),
        "classification_snapshot": getattr(record, "classification_snapshot", None),
        "created_at": record.created_at,
        "user_scope": user_scope.user_id,
    }


@router.get("", summary="List feedback events")
def list_feedback(
    job_id: Optional[str] = Query(None),
    event_type: Optional[str] = Query(None),
    limit: int = Query(50, le=200),
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    svc = FeedbackService(db)
    events = svc.get_feedback(
        user_id=user_scope.user_id,
        job_id=job_id,
        event_type=event_type,
        limit=limit,
    )
    return {
        "total": len(events),
        "user_scope": user_scope.user_id,
        "items": [
            {
                "id": e.id,
                "job_id": e.job_id,
                "event_type": e.action,
                "resume_used": e.resume_used,
                "score_snapshot": getattr(e, "score_snapshot", None),
                "classification_snapshot": getattr(e, "classification_snapshot", None),
                "notes": e.notes,
                "created_at": e.created_at,
            }
            for e in events
        ],
    }


@router.get("/stats", summary="Feedback funnel statistics")
def feedback_stats(
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """Application funnel statistics — useful for demo and dashboard."""
    svc = FeedbackService(db)
    return {"user_scope": user_scope.user_id, "funnel": svc.get_funnel_stats(user_id=user_scope.user_id)}
