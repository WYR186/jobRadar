"""Ingestion tasks — fetch and normalize job data."""
from apps.worker.main import celery_app
from infra.logging_config import get_logger

logger = get_logger(__name__)


@celery_app.task(name="ingestion.fetch_job_url")
def fetch_job_url(job_id: str, url: str) -> dict:
    """Fetch raw HTML/text from a job URL and store it."""
    logger.info("fetch_job_url called", job_id=job_id, url=url)
    try:
        from infra.db.session import SessionLocal
        from infra.db.models.job import Job, JobRawContent
        from core.adapters.manual import ManualUrlAdapter
        import uuid

        adapter = ManualUrlAdapter()
        inp = adapter.fetch(url)

        db = SessionLocal()
        try:
            raw = db.query(JobRawContent).filter(JobRawContent.job_id == job_id).first()
            if raw:
                raw.raw_text = inp.raw_text
            else:
                raw = JobRawContent(
                    id=str(uuid.uuid4()),
                    job_id=job_id,
                    raw_text=inp.raw_text,
                    ingestion_method="url_fetch",
                )
                db.add(raw)

            # Update job title/company if they were placeholders
            job = db.query(Job).filter(Job.id == job_id).first()
            if job and job.title == "[Pending extraction]" and inp.title not in ("[Pending extraction]", "[Fetch failed — pending retry]"):
                job.title = inp.title

            # Advance pipeline_status to 'content_fetched'
            if job and hasattr(job, "pipeline_status"):
                job.pipeline_status = "content_fetched"

            db.commit()
        finally:
            db.close()

        return {"job_id": job_id, "status": "fetched", "text_length": len(inp.raw_text or "")}
    except Exception as e:
        logger.error("fetch_job_url_failed", job_id=job_id, error=str(e))
        return {"job_id": job_id, "status": "error", "error": str(e)}


@celery_app.task(name="ingestion.extract_job")
def extract_job(job_id: str) -> dict:
    """Run extraction pipeline on a job's raw content."""
    logger.info("extract_job called", job_id=job_id)
    try:
        from infra.db.session import SessionLocal
        from infra.db.models.job import Job
        from core.services.extraction_service import ExtractionService

        db = SessionLocal()
        try:
            svc = ExtractionService(db)
            result = svc.extract_job(job_id, force=False)

            # Advance pipeline_status to 'extracted'
            job = db.query(Job).filter(Job.id == job_id).first()
            if job and hasattr(job, "pipeline_status"):
                job.pipeline_status = "extracted"
                db.commit()

            # Chain: after extraction completes, run score + notify via pipeline_service
            try:
                from core.services.pipeline_service import PipelineService
                pipeline_svc = PipelineService()
                owner_user_id = getattr(job, "owner_user_id", "default") if job else "default"
                pipeline_result = pipeline_svc.run_extract_score_notify(
                    db,
                    job_id,
                    user_id=owner_user_id,
                )
                logger.info(
                    "pipeline_chain_complete",
                    job_id=job_id,
                    stages=pipeline_result.stages_run,
                    errors=pipeline_result.errors,
                )
            except Exception as chain_exc:
                logger.warning(
                    "pipeline_chain_failed",
                    job_id=job_id,
                    error=str(chain_exc),
                )

            return {
                "job_id": job_id,
                "status": "extracted",
                "sponsor_decision": result.sponsor.decision.value,
                "confidence": round(result.sponsor.confidence, 3),
                "skills_count": len(result.tech_stack),
            }
        finally:
            db.close()
    except Exception as e:
        logger.error("extract_job_failed", job_id=job_id, error=str(e))
        return {"job_id": job_id, "status": "error", "error": str(e)}
