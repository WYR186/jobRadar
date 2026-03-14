"""
Ingestion Service — orchestrates the job import pipeline.

Responsibilities:
  - Accept raw input (URL or text)
  - Build CanonicalJob via normalization
  - Persist raw content
  - Run dedup check
  - Persist canonical job record
  - Return import result

This service owns the import pipeline. Routes delegate here.
"""
from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from core.schemas.job import CanonicalJob, SponsorshipStatus, JobType, JobLevel
from core.services.normalization import normalize_job_input
from core.services.dedup import DedupService, DedupResult
from infra.db.models.job import Job, JobRawContent
from infra.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class ImportUrlInput:
    url: str
    source: str = "manual"
    user_id: str = "default"
    # Optional metadata caller may provide
    title: Optional[str] = None
    company: Optional[str] = None


@dataclass
class ImportTextInput:
    title: str
    company: str
    raw_text: str
    source: str = "manual"
    user_id: str = "default"
    source_url: Optional[str] = None
    apply_url: Optional[str] = None
    location: Optional[str] = None
    posted_at: Optional[datetime] = None


@dataclass
class ImportResult:
    job_id: str
    status: str   # created | duplicate | queued
    duplicate_of: Optional[str] = None
    message: str = ""
    canonical: Optional[CanonicalJob] = None


class IngestionService:
    def __init__(self, db: Session):
        self.db = db
        self.dedup = DedupService(db)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def import_by_url(self, inp: ImportUrlInput) -> ImportResult:
        """
        Import a job by URL.
        Phase 2: stores URL + metadata, queues for actual fetch by worker.
        The worker will later populate raw_html/raw_text and re-run normalization.
        """
        job_id = str(uuid.uuid4())

        # Build minimal canonical from what we know
        canonical = CanonicalJob(
            id=job_id,
            source=inp.source,
            source_url=inp.url,
            title=inp.title or "[Pending extraction]",
            company=inp.company or "[Pending extraction]",
            ingestion_method="url_fetch",
        )

        # Dedup check on URL
        dup = self.dedup.check_by_url(inp.url, owner_user_id=inp.user_id)
        if dup.is_duplicate:
            logger.info("dedup_hit_url", url=inp.url, duplicate_of=dup.existing_job_id)
            return ImportResult(
                job_id=dup.existing_job_id,
                status="duplicate",
                duplicate_of=dup.existing_job_id,
                message=f"Already imported: {dup.existing_job_id}",
            )

        job, raw = self._persist(
            canonical,
            raw_text=None,
            raw_html=None,
            owner_user_id=inp.user_id,
        )

        logger.info("job_imported_url", job_id=job_id, url=inp.url)
        return ImportResult(
            job_id=job_id,
            status="queued",
            message="Job queued for content fetch and extraction",
            canonical=canonical,
        )

    def import_by_text(self, inp: ImportTextInput) -> ImportResult:
        """
        Import a job by pasting raw text.
        Immediately normalizes and stores canonical record.
        """
        content_hash = _hash_text(inp.raw_text)

        # Dedup check on content hash first (exact duplicate)
        dup = self.dedup.check_by_content_hash(content_hash, owner_user_id=inp.user_id)
        if dup.is_duplicate:
            logger.info("dedup_hit_hash", hash=content_hash, duplicate_of=dup.existing_job_id)
            return ImportResult(
                job_id=dup.existing_job_id,
                status="duplicate",
                duplicate_of=dup.existing_job_id,
                message=f"Identical content already imported: {dup.existing_job_id}",
            )

        job_id = str(uuid.uuid4())

        # Normalize input into CanonicalJob
        canonical = normalize_job_input(
            job_id=job_id,
            title=inp.title,
            company=inp.company,
            raw_text=inp.raw_text,
            source=inp.source,
            source_url=inp.source_url,
            apply_url=inp.apply_url,
            location=inp.location,
            posted_at=inp.posted_at,
            content_hash=content_hash,
            ingestion_method="manual",
        )

        # Dedup check on composite key (fuzzy duplicate)
        dedup_key = self.dedup.build_dedup_key(canonical)
        dup2 = self.dedup.check_by_dedup_key(dedup_key, owner_user_id=inp.user_id)
        if dup2.is_duplicate:
            logger.info("dedup_hit_key", key=dedup_key, duplicate_of=dup2.existing_job_id)
            return ImportResult(
                job_id=dup2.existing_job_id,
                status="duplicate",
                duplicate_of=dup2.existing_job_id,
                message=f"Similar job already exists: {dup2.existing_job_id}",
            )

        job, raw = self._persist(
            canonical,
            raw_text=inp.raw_text,
            dedup_key=dedup_key,
            owner_user_id=inp.user_id,
        )

        logger.info("job_imported_text", job_id=job_id, title=inp.title, company=inp.company)
        return ImportResult(
            job_id=job_id,
            status="created",
            message="Job imported and normalized",
            canonical=canonical,
        )

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _persist(
        self,
        canonical: CanonicalJob,
        raw_text: Optional[str] = None,
        raw_html: Optional[str] = None,
        dedup_key: Optional[str] = None,
        owner_user_id: str = "default",
    ) -> tuple[Job, JobRawContent]:
        content_hash = canonical.content_hash or (_hash_text(raw_text) if raw_text else None)
        content_length = len(raw_text.encode()) if raw_text else None

        job = Job(
            id=canonical.id,
            owner_user_id=owner_user_id,
            source=canonical.source,
            source_url=canonical.source_url,
            source_job_id=canonical.source_job_id,
            apply_url=canonical.apply_url,
            title=canonical.title,
            company_name=canonical.company,
            location=canonical.location,
            remote=canonical.remote,
            job_type=canonical.job_type.value if canonical.job_type else "unknown",
            level=canonical.level.value if canonical.level else "unknown",
            sponsorship_status=canonical.sponsorship_status.value if canonical.sponsorship_status else "unknown",
            tech_stack=canonical.tech_stack,
            domains=canonical.domains,
            posted_at=canonical.posted_at,
            content_hash=content_hash,
            ingestion_method=canonical.ingestion_method,
            dedup_key=dedup_key,
        )

        raw = JobRawContent(
            id=str(uuid.uuid4()),
            job_id=canonical.id,
            raw_text=raw_text,
            raw_html=raw_html,
            content_hash=content_hash,
            content_length=content_length,
            ingestion_method=canonical.ingestion_method,
        )

        self.db.add(job)
        self.db.add(raw)
        self.db.commit()
        self.db.refresh(job)
        return job, raw


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _hash_text(text: str) -> str:
    """SHA256 hash of text content."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
