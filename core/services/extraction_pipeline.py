"""
Extraction Pipeline — Phase 3 main orchestrator.

Stages:
  1. Pre-process: clean and validate raw text
  2. Section split: split into logical JD sections
  3. Extract:
     a. Sponsor / work auth signals (SponsorExtractor)
     b. Skills (SkillsExtractor)
     c. Experience (ExperienceExtractor)
     d. Remote type (RemoteExtractor)
  4. Sponsor detection: aggregate signals → SponsorDetectionResult
  5. Job family detection: infer from skills + domains
  6. Assemble: build ExtractionResult
  7. (Phase 4 hook) LLM enhancement placeholder

Usage:
  pipeline = ExtractionPipeline()
  result = pipeline.run(job_id="...", raw_text="...")
"""
from __future__ import annotations

from datetime import datetime

from core.schemas.extraction import (
    ExtractionResult, EvidenceSpan, SkillsExtraction, ExperienceExtraction,
    SponsorDecision, EXTRACTOR_VERSION, PIPELINE_VERSION,
)
from core.schemas.job import SponsorshipStatus, JobType, JobLevel
from core.services.jd_section_splitter import split_jd_sections
from core.services.extractors.sponsor import SponsorExtractor
from core.services.extractors.skills import SkillsExtractor
from core.services.extractors.experience import ExperienceExtractor
from core.services.extractors.remote import RemoteExtractor
from core.services.sponsor_detection import (
    build_sponsor_result, sponsor_decision_to_status, build_red_flags
)
from infra.logging_config import get_logger

logger = get_logger(__name__)

# Singleton extractor instances (stateless, reusable)
_sponsor_ext = SponsorExtractor()
_skills_ext = SkillsExtractor()
_exp_ext = ExperienceExtractor()
_remote_ext = RemoteExtractor()


class ExtractionPipeline:
    """
    Main JD intelligence pipeline.

    Designed to be extended with LLM stages in Phase 4.
    Each stage is independently testable.
    """

    def run(
        self,
        job_id: str,
        raw_text: str,
        title: str = "",
        company: str = "",
        existing_job_type: str = "unknown",
    ) -> ExtractionResult:
        """Run the full extraction pipeline on a job's raw text."""
        logger.info("extraction_pipeline_start", job_id=job_id)

        if not raw_text or not raw_text.strip():
            logger.warning("extraction_empty_text", job_id=job_id)
            return self._empty_result(job_id)

        # Stage 1: Section split
        section_map = split_jd_sections(raw_text)

        # Stage 2a: Sponsor extraction
        sponsor_evidence, sponsor_data = _sponsor_ext.extract(section_map)

        # Stage 2b: Skills extraction
        skills_evidence, skills_data = _skills_ext.extract(section_map)

        # Stage 2c: Experience extraction
        exp_evidence, exp_data = _exp_ext.extract(section_map)

        # Stage 2d: Remote extraction
        remote_evidence, remote_data = _remote_ext.extract(section_map)

        # Stage 3: Sponsor detection
        sponsor_result = build_sponsor_result(
            work_auth_signals=sponsor_data["work_auth_signals"],
            deny_matches=sponsor_data["deny_matches"],
            confirm_matches=sponsor_data["confirm_matches"],
            clearance_matches=sponsor_data["clearance_matches"],
        )

        # Stage 4: Red flags
        red_flags = build_red_flags(
            sponsor_data["work_auth_signals"],
            sponsor_data["clearance_matches"],
        )
        realism_notes = _build_realism_notes(
            sponsor_result, skills_data, exp_data, title
        )

        # Stage 5: Job family / domain
        domains = skills_data.get("domains", [])
        job_family = _detect_job_family(title, domains, skills_data.get("tech_stack", []))
        job_type = _detect_job_type(title, existing_job_type)
        level = _detect_level(title, exp_data.get("min_years"))

        # Convenience aliases
        sponsorship_status = sponsor_decision_to_status(sponsor_result.decision)
        sponsorship_confidence = sponsor_result.confidence

        # Collect all evidence
        all_evidence: list[EvidenceSpan] = (
            sponsor_evidence + skills_evidence + exp_evidence + remote_evidence
        )

        # Signal types present
        signal_types = list({e.signal_type for e in all_evidence})

        # Raw signals dict (for backwards compat)
        raw_signals = {
            "deny_matches": sponsor_data["deny_matches"],
            "confirm_matches": sponsor_data["confirm_matches"],
            "clearance_matches": sponsor_data["clearance_matches"],
            "years_experience": exp_data.get("min_years"),
            "education_level": exp_data.get("education_level"),
            "remote_type": remote_data.get("remote_type"),
        }

        result = ExtractionResult(
            job_id=job_id,
            extraction_method="rule_based",
            extracted_at=datetime.utcnow(),
            section_map=section_map,
            summary=None,  # [LLM] Phase 4
            job_family=job_family,
            level=level,
            job_type=job_type,
            sponsor=sponsor_result,
            sponsorship_status=sponsorship_status,
            sponsorship_confidence=sponsorship_confidence,
            sponsorship_notes=sponsor_result.notes,
            work_auth_signals=sponsor_data["work_auth_signals"],
            signal_types=signal_types,
            red_flags=red_flags,
            skills=SkillsExtraction(
                required=skills_data.get("required_skills", []),
                preferred=skills_data.get("preferred_skills", []),
                tech_stack=skills_data.get("tech_stack", []),
            ),
            required_skills=skills_data.get("required_skills", []),
            preferred_skills=skills_data.get("preferred_skills", []),
            tech_stack=skills_data.get("tech_stack", []),
            domains=domains,
            experience=ExperienceExtraction(
                min_years=exp_data.get("min_years"),
                education_level=exp_data.get("education_level"),
                education_fields=exp_data.get("education_fields", []),
            ),
            min_experience_years=exp_data.get("min_years"),
            remote_type=remote_data.get("remote_type"),
            evidence_spans=all_evidence,
            realism_notes=realism_notes,
            raw_signals=raw_signals,
        )

        logger.info(
            "extraction_pipeline_complete",
            job_id=job_id,
            sponsor_decision=sponsor_result.decision.value,
            sponsor_confidence=round(sponsorship_confidence, 3),
            skills_count=len(skills_data.get("tech_stack", [])),
            evidence_count=len(all_evidence),
        )

        return result

    def _empty_result(self, job_id: str) -> ExtractionResult:
        from core.services.sponsor_detection import build_sponsor_result
        return ExtractionResult(
            job_id=job_id,
            extraction_method="rule_based",
            extracted_at=datetime.utcnow(),
            section_map={},
            sponsor=build_sponsor_result([], [], [], []),
            sponsorship_status=SponsorshipStatus.UNKNOWN,
            sponsorship_confidence=0.0,
        )


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _detect_job_family(title: str, domains: list[str], tech_stack: list[str]) -> str | None:
    title_lower = title.lower()
    if any(kw in title_lower for kw in ["machine learning", "ml engineer", "ai engineer", "data scientist"]):
        return "ml"
    if any(kw in title_lower for kw in ["data engineer", "analytics engineer", "data platform"]):
        return "data"
    if any(kw in title_lower for kw in ["systems", "embedded", "kernel", "firmware"]):
        return "systems"
    if domains:
        return domains[0]  # Use first detected domain
    return "swe"  # Default


def _detect_job_type(title: str, existing: str) -> JobType:
    if existing and existing != "unknown":
        try:
            return JobType(existing)
        except ValueError:
            pass
    title_lower = title.lower()
    if any(kw in title_lower for kw in ["intern", "internship", "co-op"]):
        return JobType.INTERN
    if any(kw in title_lower for kw in ["new grad", "new graduate", "university grad"]):
        return JobType.NEW_GRAD
    return JobType.UNKNOWN


def _detect_level(title: str, min_years: int | None) -> JobLevel:
    title_lower = title.lower()
    if any(kw in title_lower for kw in ["intern", "internship"]):
        return JobLevel.INTERN
    if any(kw in title_lower for kw in ["senior", "sr.", "staff", "principal", "lead"]):
        return JobLevel.SENIOR
    if any(kw in title_lower for kw in ["junior", "jr.", "associate", "entry"]):
        return JobLevel.ENTRY
    if min_years is not None:
        if min_years <= 2:
            return JobLevel.ENTRY
        if min_years <= 5:
            return JobLevel.MID
        return JobLevel.SENIOR
    return JobLevel.UNKNOWN


def _build_realism_notes(
    sponsor_result,
    skills_data: dict,
    exp_data: dict,
    title: str,
) -> list[str]:
    notes: list[str] = []

    if sponsor_result.decision == SponsorDecision.NO:
        notes.append("Sponsorship denied — skip unless you have independent work authorization.")
    elif sponsor_result.decision == SponsorDecision.UNCLEAR:
        notes.append("No explicit sponsorship signal — recommend verifying via company's immigration policy.")

    min_years = exp_data.get("min_years")
    if min_years and min_years > 3:
        title_lower = title.lower()
        if "intern" in title_lower or "new grad" in title_lower:
            notes.append(f"JD requires {min_years}+ years experience but title suggests entry-level — possible mismatch.")

    edu_level = exp_data.get("education_level")
    if edu_level == "phd":
        notes.append("PhD preferred/required — may be overqualified filter for typical MS applicants.")

    return notes
