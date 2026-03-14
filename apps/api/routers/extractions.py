"""
Extraction API routes — Phase 3.

Routes:
  POST /jobs/{id}/extract       — run extraction (skip if exists)
  GET  /jobs/{id}/extraction    — get extraction result
  POST /jobs/{id}/reextract     — force re-extraction
  GET  /jobs/{id}/intelligence  — rich intelligence view (superset of extraction)
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from apps.api.dependencies import get_session, get_user_scope
from core.services.extraction_service import ExtractionService
from core.services.user_scope import UserScope
from infra.db.models.job import Job

router = APIRouter()


@router.post("/{job_id}/extract", summary="Run JD extraction pipeline")
def extract_job(
    job_id: str,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """
    Run the JD intelligence extraction pipeline on a job.

    - If extraction already exists: returns existing result (use /reextract to force)
    - Requires: job must exist. Raw text helps but not required.
    - Returns: ExtractionResult as JSON
    """
    job = (
        db.query(Job)
        .filter(Job.id == job_id, Job.owner_user_id == user_scope.user_id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    svc = ExtractionService(db)
    try:
        result = svc.extract_job(job_id, force=False)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    return _serialize_extraction(result)


@router.get("/{job_id}/extraction", summary="Get extraction result")
def get_extraction(
    job_id: str,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """
    Retrieve the latest extraction result for a job.
    Returns 404 if extraction has not been run yet.
    """
    job = (
        db.query(Job)
        .filter(Job.id == job_id, Job.owner_user_id == user_scope.user_id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    svc = ExtractionService(db)
    result = svc.get_extraction(job_id)
    if not result:
        raise HTTPException(
            status_code=404,
            detail="No extraction found. Run POST /jobs/{id}/extract first."
        )

    return _serialize_extraction(result)


@router.post("/{job_id}/reextract", summary="Force re-extraction")
def reextract_job(
    job_id: str,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """
    Force re-run of extraction pipeline, replacing existing result.
    Use this when:
    - Raw text was updated
    - Extractor version was bumped
    - Manual override needed
    """
    job = (
        db.query(Job)
        .filter(Job.id == job_id, Job.owner_user_id == user_scope.user_id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    svc = ExtractionService(db)
    try:
        result = svc.reextract_job(job_id)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    return {**_serialize_extraction(result), "_reextracted": True}


@router.get("/{job_id}/intelligence", summary="Get rich intelligence view")
def get_intelligence(
    job_id: str,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    """
    Rich intelligence view combining job metadata + extraction result.

    This is the primary endpoint for decision support. Includes:
    - Sponsor decision + confidence + evidence
    - Red flags for international students
    - Skill match data
    - Realism notes
    - Raw evidence spans
    """
    job = (
        db.query(Job)
        .filter(Job.id == job_id, Job.owner_user_id == user_scope.user_id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    svc = ExtractionService(db)
    result = svc.get_extraction(job_id)

    intelligence: dict = {
        "job_id": job_id,
        "title": job.title,
        "company": job.company_name,
        "location": job.location,
        "apply_url": job.apply_url,
        "source_url": job.source_url,

        # Decision support
        "sponsor": None,
        "red_flags": [],
        "realism_notes": [],
        "extraction_status": "pending" if not result else "complete",

        # Placeholders for Phase 4
        "_placeholders": {
            "score": "not yet computed — Phase 3 scoring",
            "worth_applying": "not yet computed — Phase 3 scoring",
            "recommended_resume": "not yet computed — Phase 3 scoring",
            "summary": "not yet available — Phase 4 LLM",
        }
    }

    if result:
        intelligence.update({
            "sponsor": {
                "decision": result.sponsor.decision.value,
                "confidence": round(result.sponsor.confidence, 3),
                "notes": result.sponsor.notes,
                "deny_signals": result.sponsor.deny_signals[:3],
                "confirm_signals": result.sponsor.confirm_signals[:3],
                "clearance_signals": result.sponsor.clearance_signals[:3],
            },
            "red_flags": result.red_flags,
            "realism_notes": result.realism_notes,
            "job_family": result.job_family,
            "level": result.level.value,
            "job_type": result.job_type.value,
            "remote_type": result.remote_type,
            "required_skills": result.required_skills,
            "preferred_skills": result.preferred_skills[:10],
            "tech_stack": result.tech_stack[:15],
            "domains": result.domains,
            "min_experience_years": result.min_experience_years,
            "evidence_count": len(result.evidence_spans),
            "extraction_method": result.extraction_method,
            "extractor_version": result.extractor_version,
            "pipeline_version": result.pipeline_version,
            "extracted_at": result.extracted_at,
        })

    return intelligence


# ------------------------------------------------------------------
# Serialization
# ------------------------------------------------------------------

def _serialize_extraction(result) -> dict:
    return {
        "job_id": result.job_id,
        "schema_version": result.schema_version,
        "extractor_version": result.extractor_version,
        "pipeline_version": result.pipeline_version,
        "extraction_method": result.extraction_method,
        "extracted_at": result.extracted_at,

        # Sponsor (primary value prop)
        "sponsor": {
            "decision": result.sponsor.decision.value,
            "confidence": round(result.sponsor.confidence, 3),
            "notes": result.sponsor.notes,
            "deny_signals": result.sponsor.deny_signals,
            "confirm_signals": result.sponsor.confirm_signals,
            "clearance_signals": result.sponsor.clearance_signals,
        },
        "sponsorship_status": result.sponsorship_status.value,
        "sponsorship_confidence": round(result.sponsorship_confidence, 3),

        # Work auth
        "work_auth_signals": [s.model_dump() for s in result.work_auth_signals],
        "signal_types": result.signal_types,
        "red_flags": result.red_flags,

        # Classification
        "job_family": result.job_family,
        "level": result.level.value,
        "job_type": result.job_type.value,
        "remote_type": result.remote_type,

        # Skills
        "required_skills": result.required_skills,
        "preferred_skills": result.preferred_skills,
        "tech_stack": result.tech_stack,
        "domains": result.domains,

        # Experience
        "min_experience_years": result.min_experience_years,

        # Evidence
        "evidence_spans": [e.model_dump() for e in result.evidence_spans],
        "realism_notes": result.realism_notes,

        # Metadata
        "summary": result.summary,  # None until Phase 4
        "_placeholders": {
            "summary": "Phase 4 — LLM enhancement",
            "prompt_version": "Phase 4 — LLM enhancement",
        }
    }
