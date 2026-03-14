"""Job service — business logic for job read operations."""
from __future__ import annotations

from typing import Optional
from sqlalchemy.orm import Session

from infra.db.models.job import Job, JobRawContent
from infra.logging_config import get_logger

logger = get_logger(__name__)


class JobService:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, job_id: str, user_id: str = "default") -> Optional[Job]:
        return (
            self.db.query(Job)
            .filter(
                Job.id == job_id,
                Job.owner_user_id == user_id,
            )
            .first()
        )

    def get_raw_content(self, job_id: str) -> Optional[JobRawContent]:
        return self.db.query(JobRawContent).filter(JobRawContent.job_id == job_id).first()

    def list_jobs(
        self,
        sponsorship_status: Optional[str] = None,
        job_type: Optional[str] = None,
        source: Optional[str] = None,
        remote: Optional[bool] = None,
        limit: int = 50,
        offset: int = 0,
        user_id: str = "default",
    ) -> tuple[int, list[Job]]:
        q = self.db.query(Job).filter(Job.owner_user_id == user_id)
        if sponsorship_status:
            q = q.filter(Job.sponsorship_status == sponsorship_status)
        if job_type:
            q = q.filter(Job.job_type == job_type)
        if source:
            q = q.filter(Job.source == source)
        if remote is not None:
            q = q.filter(Job.remote == remote)
        total = q.count()
        items = q.order_by(Job.created_at.desc()).offset(offset).limit(limit).all()
        return total, items

    def needs_extraction(self, job_id: str) -> bool:
        """True if job has raw content but no extraction record yet."""
        job = self.get_by_id(job_id)
        if not job:
            return False
        return job.raw_content is not None and job.extraction is None
