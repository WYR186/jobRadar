import uuid
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel

from apps.api.dependencies import get_session, get_user_scope
from core.services.user_scope import UserScope
from core.services.ingestion_service import IngestionService, ImportUrlInput, ImportTextInput
from core.services.pipeline_service import PipelineService
from infra.db.models.job import Job

router = APIRouter()


# ------------------------------------------------------------------
# Request models
# ------------------------------------------------------------------

class ImportUrlRequest(BaseModel):
    url: str
    source: str = "manual"


class ImportTextRequest(BaseModel):
    title: str
    company: str
    raw_text: str
    source: str = "manual"
    source_url: Optional[str] = None
    apply_url: Optional[str] = None
    location: Optional[str] = None
    posted_at: Optional[datetime] = None


# ------------------------------------------------------------------
# Routes
# ------------------------------------------------------------------

@router.post("/import/url", summary="Import a job by URL")
def import_job_by_url(
    req: ImportUrlRequest,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    svc = IngestionService(db)
    result = svc.import_by_url(
        ImportUrlInput(
            url=req.url,
            source=req.source,
            user_id=user_scope.user_id,
        )
    )
    return {
        "job_id": result.job_id,
        "status": result.status,
        "message": result.message,
        "duplicate_of": result.duplicate_of,
        "user_scope": user_scope.user_id,
    }


@router.post("/import/text", summary="Import a job by pasting raw text/JD")
def import_job_by_text(
    req: ImportTextRequest,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    svc = IngestionService(db)
    result = svc.import_by_text(
        ImportTextInput(
            title=req.title,
            company=req.company,
            raw_text=req.raw_text,
            source=req.source,
            user_id=user_scope.user_id,
            source_url=req.source_url,
            apply_url=req.apply_url,
            location=req.location,
            posted_at=req.posted_at,
        )
    )
    return {
        "job_id": result.job_id,
        "status": result.status,
        "message": result.message,
        "duplicate_of": result.duplicate_of,
        "canonical": result.canonical.model_dump() if result.canonical else None,
        "user_scope": user_scope.user_id,
    }


@router.get("", summary="List jobs")
def list_jobs(
    sponsorship_status: Optional[str] = Query(None, description="Filter: confirmed|likely|unknown|unlikely|denied"),
    job_type: Optional[str] = Query(None, description="Filter: intern|new_grad|full_time|unknown"),
    source: Optional[str] = Query(None),
    remote: Optional[bool] = Query(None),
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    q = db.query(Job).filter(Job.owner_user_id == user_scope.user_id)
    if sponsorship_status:
        q = q.filter(Job.sponsorship_status == sponsorship_status)
    if job_type:
        q = q.filter(Job.job_type == job_type)
    if source:
        q = q.filter(Job.source == source)
    if remote is not None:
        q = q.filter(Job.remote == remote)
    total = q.count()
    jobs = q.order_by(Job.created_at.desc()).offset(offset).limit(limit).all()
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "user_scope": user_scope.user_id,
        "items": [_job_summary(j) for j in jobs],
    }


@router.get("/{job_id}", summary="Get job detail")
def get_job(
    job_id: str,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    job = (
        db.query(Job)
        .filter(Job.id == job_id, Job.owner_user_id == user_scope.user_id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return _job_detail(job, db)


@router.post("/{job_id}/pipeline", summary="Run full pipeline for a job")
def run_job_pipeline(
    job_id: str,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """
    Trigger the full extract → score → notify pipeline for a job.

    Each stage is run defensively; errors per stage are collected and
    returned rather than aborting the request.

    Returns PipelineResult with stages_run, per-stage errors,
    final_classification, and score_stale flag.
    """
    job = (
        db.query(Job)
        .filter(Job.id == job_id, Job.owner_user_id == user_scope.user_id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    svc = PipelineService()
    result = svc.run_full_pipeline(db, job_id, user_id=user_scope.user_id)
    return result.model_dump()


# ------------------------------------------------------------------
# Serialization helpers
# ------------------------------------------------------------------

def _job_summary(job: Job) -> dict:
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
        "apply_url": job.apply_url,
        "posted_at": job.posted_at,
        "created_at": job.created_at,
    }


def _job_detail(job: Job, db: Session) -> dict:
    d = _job_summary(job)
    d.update({
        "source_url": job.source_url,
        "source_job_id": job.source_job_id,
        "tech_stack": job.tech_stack,
        "domains": job.domains,
        "sponsorship_notes": job.sponsorship_notes,
        "us_work_auth_required": job.us_work_auth_required,
        "ingestion_method": job.ingestion_method,
        "content_hash": job.content_hash,
        "expires_at": job.expires_at,
        "updated_at": job.updated_at,
        # Inline raw content summary
        "has_raw_text": job.raw_content is not None and job.raw_content.raw_text is not None,
        "has_extraction": job.extraction is not None,
    })
    return d
