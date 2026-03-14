"""
Extraction Service — persistence layer for ExtractionResult.

Responsibilities:
  - Save ExtractionResult to job_extractions table
  - Update the parent Job record with extraction summary
  - Support versioned writes (new row per run, track latest)
  - Support reprocessing (delete + reinsert)
  - Provide latest extraction retrieval
"""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from core.schemas.extraction import ExtractionResult
from core.services.extraction_pipeline import ExtractionPipeline
from infra.db.models.job import Job, JobRawContent, JobExtraction
from infra.logging_config import get_logger

logger = get_logger(__name__)

_pipeline = ExtractionPipeline()


class ExtractionService:
    def __init__(self, db: Session):
        self.db = db

    def extract_job(self, job_id: str, force: bool = False) -> ExtractionResult:
        """
        Run extraction pipeline on a job and persist result.

        Args:
            job_id: The job to extract
            force: If True, re-extract even if extraction already exists

        Returns:
            ExtractionResult

        Raises:
            ValueError: If job not found or has no raw text
        """
        job = self.db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise ValueError(f"Job not found: {job_id}")

        # Check existing extraction
        if job.extraction and not force:
            logger.info("extraction_already_exists", job_id=job_id)
            return self._load_existing(job.extraction)

        # Get raw text
        raw_content = self.db.query(JobRawContent).filter(
            JobRawContent.job_id == job_id
        ).first()

        raw_text = ""
        if raw_content and raw_content.raw_text:
            raw_text = raw_content.raw_text
        elif job.raw_content and job.raw_content.raw_text:
            raw_text = job.raw_content.raw_text

        if not raw_text:
            logger.warning("extraction_no_raw_text", job_id=job_id)
            # Still run pipeline — it will produce an empty result

        # Run pipeline
        result = _pipeline.run(
            job_id=job_id,
            raw_text=raw_text,
            title=job.title,
            company=job.company_name,
            existing_job_type=job.job_type or "unknown",
        )

        # Persist
        self._persist(job, result)
        return result

    def get_extraction(self, job_id: str) -> Optional[ExtractionResult]:
        """Retrieve the latest extraction for a job."""
        extraction = self.db.query(JobExtraction).filter(
            JobExtraction.job_id == job_id
        ).first()
        if not extraction:
            return None
        return self._load_existing(extraction)

    def reextract_job(self, job_id: str) -> ExtractionResult:
        """Force re-extraction, replacing existing result."""
        return self.extract_job(job_id, force=True)

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _persist(self, job: Job, result: ExtractionResult) -> JobExtraction:
        """Save extraction result. Replaces existing if present."""
        # Delete old extraction if exists
        old = self.db.query(JobExtraction).filter(
            JobExtraction.job_id == job.id
        ).first()
        if old:
            self.db.delete(old)
            self.db.flush()

        extraction = JobExtraction(
            id=str(uuid.uuid4()),
            job_id=job.id,
            schema_version=result.schema_version,
            extractor_version=result.extractor_version,
            pipeline_version=result.pipeline_version,
            extraction_method=result.extraction_method,

            # Sponsor
            sponsorship_status=result.sponsorship_status.value,
            sponsorship_confidence=result.sponsorship_confidence,
            sponsorship_notes=result.sponsorship_notes,

            # Skills
            tech_stack=result.tech_stack,
            domains=result.domains,
            required_skills=result.required_skills,
            preferred_skills=result.preferred_skills,
            min_experience_years=result.min_experience_years,

            # Phase 3 new fields
            summary=result.summary,
            job_family=result.job_family,
            red_flags=result.red_flags,
            realism_notes=result.realism_notes,
            work_auth_signals=[s.model_dump() for s in result.work_auth_signals],
            evidence_spans=[e.model_dump() for e in result.evidence_spans],
            signal_types=result.signal_types,
            prompt_version=result.prompt_version,

            raw_signals=result.raw_signals,
            extracted_at=result.extracted_at,
        )

        self.db.add(extraction)

        # Update parent Job with extraction summary
        job.sponsorship_status = result.sponsorship_status.value
        job.tech_stack = result.tech_stack
        job.domains = result.domains
        if result.level and result.level.value != "unknown":
            job.level = result.level.value
        if result.job_type and result.job_type.value != "unknown":
            job.job_type = result.job_type.value

        self.db.commit()
        self.db.refresh(extraction)
        logger.info("extraction_persisted", job_id=job.id, extraction_id=extraction.id)
        return extraction

    def _load_existing(self, extraction: JobExtraction) -> ExtractionResult:
        """Reconstruct ExtractionResult from DB record."""
        from core.schemas.extraction import (
            WorkAuthSignal, EvidenceSpan, SkillsExtraction, ExperienceExtraction,
            SponsorDetectionResult, SponsorDecision
        )
        from core.schemas.job import SponsorshipStatus, JobLevel, JobType

        # Reconstruct sponsor result from raw_signals
        deny = extraction.raw_signals.get("deny_matches", []) if extraction.raw_signals else []
        confirm = extraction.raw_signals.get("confirm_matches", []) if extraction.raw_signals else []
        clearance = extraction.raw_signals.get("clearance_matches", []) if extraction.raw_signals else []

        # Map status back to decision
        status = extraction.sponsorship_status or "unknown"
        decision_map = {"confirmed": SponsorDecision.YES, "denied": SponsorDecision.NO}
        decision = decision_map.get(status, SponsorDecision.UNCLEAR)

        sponsor = SponsorDetectionResult(
            decision=decision,
            confidence=extraction.sponsorship_confidence or 0.0,
            deny_signals=deny,
            confirm_signals=confirm,
            clearance_signals=clearance,
            notes=extraction.sponsorship_notes,
        )

        # Reconstruct work_auth_signals
        work_auth_signals = []
        if extraction.work_auth_signals:
            for s in extraction.work_auth_signals:
                try:
                    work_auth_signals.append(WorkAuthSignal(**s))
                except Exception:
                    pass

        # Reconstruct evidence_spans
        evidence_spans = []
        if extraction.evidence_spans:
            for e in extraction.evidence_spans:
                try:
                    evidence_spans.append(EvidenceSpan(**e))
                except Exception:
                    pass

        return ExtractionResult(
            schema_version=extraction.schema_version or "2.0",
            extractor_version=extraction.extractor_version or "0.3",
            pipeline_version=extraction.pipeline_version or "3.0",
            prompt_version=extraction.prompt_version,
            extraction_method=extraction.extraction_method or "rule_based",
            job_id=extraction.job_id,
            extracted_at=extraction.extracted_at or datetime.utcnow(),
            summary=extraction.summary,
            job_family=extraction.job_family,
            level=JobLevel(extraction.raw_signals.get("level", "unknown")) if extraction.raw_signals else JobLevel.UNKNOWN,
            sponsor=sponsor,
            sponsorship_status=SponsorshipStatus(status),
            sponsorship_confidence=extraction.sponsorship_confidence or 0.0,
            sponsorship_notes=extraction.sponsorship_notes,
            work_auth_signals=work_auth_signals,
            signal_types=extraction.signal_types or [],
            red_flags=extraction.red_flags or [],
            skills=SkillsExtraction(
                required=extraction.required_skills or [],
                preferred=extraction.preferred_skills or [],
                tech_stack=extraction.tech_stack or [],
            ),
            required_skills=extraction.required_skills or [],
            preferred_skills=extraction.preferred_skills or [],
            tech_stack=extraction.tech_stack or [],
            domains=extraction.domains or [],
            experience=ExperienceExtraction(
                min_years=extraction.min_experience_years,
            ),
            min_experience_years=extraction.min_experience_years,
            evidence_spans=evidence_spans,
            realism_notes=extraction.realism_notes or [],
            raw_signals=extraction.raw_signals or {},
        )
