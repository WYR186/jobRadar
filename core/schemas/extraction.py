"""
Extraction schema contracts — Phase 3.

These are the shared contracts for the JD intelligence pipeline output.
Frozen. Do not modify without bumping schema_version.

Change log:
  1.0 (Phase 1): Basic ExtractionResult in job.py
  2.0 (Phase 3): Full intelligence output with EvidenceSpan, WorkAuthSignal, section_map
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum

from core.schemas.job import SponsorshipStatus, JobType, JobLevel

EXTRACTION_SCHEMA_VERSION = "2.0"
PIPELINE_VERSION = "3.0"
EXTRACTOR_VERSION = "0.3"


class SponsorDecision(str, Enum):
    """Final sponsor determination."""
    YES = "yes"          # Will sponsor — evidence found
    NO = "no"            # Will NOT sponsor — denial evidence found
    UNCLEAR = "unclear"  # No clear signals either way


class WorkAuthSignalType(str, Enum):
    """Types of work authorization signals found in a JD."""
    SPONSOR_CONFIRM = "sponsor_confirm"      # "will sponsor H1B"
    SPONSOR_DENY = "sponsor_deny"            # "will not sponsor"
    CLEARANCE_REQUIRED = "clearance"         # "security clearance required"
    CITIZENSHIP_REQUIRED = "citizenship"     # "must be US citizen"
    WORK_AUTH_REQUIRED = "work_auth"         # "must be authorized to work"
    NO_CPT_OPT = "no_cpt_opt"              # "no CPT/OPT"
    EXPORT_CONTROL = "export_control"        # ITAR/EAR
    USCIS_COMPLIANT = "uscis_compliant"     # positive signal
    EQUAL_OPPORTUNITY = "equal_opportunity"  # EEO — neutral/positive


class JDSection(str, Enum):
    RESPONSIBILITIES = "responsibilities"
    REQUIREMENTS = "requirements"
    PREFERRED = "preferred"
    WORK_AUTH = "work_auth"
    BENEFITS = "benefits"
    COMPANY = "company"
    EDUCATION = "education"
    MISC = "misc"


class EvidenceSpan(BaseModel):
    """A piece of evidence extracted from a JD."""
    text: str = Field(..., description="The raw text span that triggered this signal")
    section: str = Field(..., description="Which JD section this came from")
    signal_type: str = Field(..., description="What type of signal this represents")
    confidence: float = Field(ge=0.0, le=1.0, description="How confident we are in this signal")
    start_char: Optional[int] = Field(default=None, description="Character offset in raw text")
    end_char: Optional[int] = Field(default=None)


class WorkAuthSignal(BaseModel):
    """A structured work authorization / visa signal."""
    signal_type: WorkAuthSignalType
    text: str                   # Raw matched text
    section: str                # JD section
    is_restrictive: bool        # True = bad for international students (F1-OPT)
    confidence: float = Field(ge=0.0, le=1.0)


class SkillsExtraction(BaseModel):
    """Extracted skill data."""
    required: list[str] = Field(default_factory=list)
    preferred: list[str] = Field(default_factory=list)
    tech_stack: list[str] = Field(default_factory=list)  # All mentioned tech


class ExperienceExtraction(BaseModel):
    """Extracted experience requirements."""
    min_years: Optional[int] = None
    max_years: Optional[int] = None
    education_level: Optional[str] = None     # bs | ms | phd | none
    education_fields: list[str] = Field(default_factory=list)  # CS, EE, etc.


class SponsorDetectionResult(BaseModel):
    """Output of the sponsor detection sub-pipeline."""
    decision: SponsorDecision
    confidence: float = Field(ge=0.0, le=1.0)
    signals: list[WorkAuthSignal] = Field(default_factory=list)
    deny_signals: list[str] = Field(default_factory=list)    # matched deny phrases
    confirm_signals: list[str] = Field(default_factory=list) # matched confirm phrases
    clearance_signals: list[str] = Field(default_factory=list)
    notes: Optional[str] = None  # brief human-readable summary


class ExtractionResult(BaseModel):
    """
    Full JD intelligence extraction result.

    Schema v2.0 — Phase 3.
    All fields populated by deterministic pipeline.
    Fields marked [LLM] are placeholders until Phase 4.
    """
    schema_version: str = Field(default=EXTRACTION_SCHEMA_VERSION)
    extractor_version: str = Field(default=EXTRACTOR_VERSION)
    pipeline_version: str = Field(default=PIPELINE_VERSION)
    prompt_version: Optional[str] = Field(default=None, description="[LLM] Placeholder for Phase 4")
    extraction_method: str = Field(default="rule_based", description="rule_based | llm | hybrid")

    job_id: str
    extracted_at: datetime = Field(default_factory=datetime.utcnow)

    # JD structure
    section_map: dict[str, str] = Field(
        default_factory=dict,
        description="Section name → section text. For debug and LLM input."
    )

    # High-level classification
    summary: Optional[str] = Field(default=None, description="[LLM] 1-2 sentence summary. Placeholder until Phase 4.")
    job_family: Optional[str] = Field(default=None, description="swe | ml | data | systems | other")
    level: JobLevel = JobLevel.UNKNOWN
    job_type: JobType = JobType.UNKNOWN

    # === SPONSOR / WORK AUTH === (core value prop for international students)
    sponsor: SponsorDetectionResult = Field(
        ...,
        description="Full sponsor detection output. The most important field."
    )
    # Convenience aliases for backwards compat with Phase 1/2 API consumers
    sponsorship_status: SponsorshipStatus = SponsorshipStatus.UNKNOWN
    sponsorship_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    sponsorship_notes: Optional[str] = None

    # Work auth signals
    work_auth_signals: list[WorkAuthSignal] = Field(default_factory=list)
    signal_types: list[str] = Field(default_factory=list, description="All detected signal type names")

    # Red flags (things that are bad for international students)
    red_flags: list[str] = Field(
        default_factory=list,
        description="Human-readable list of red flags. E.g. 'Clearance required', 'No CPT/OPT'."
    )

    # Skills
    skills: SkillsExtraction = Field(default_factory=SkillsExtraction)
    # Convenience aliases
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    tech_stack: list[str] = Field(default_factory=list)
    domains: list[str] = Field(default_factory=list)

    # Experience
    experience: ExperienceExtraction = Field(default_factory=ExperienceExtraction)
    min_experience_years: Optional[int] = None  # convenience alias

    # Remote
    remote_type: Optional[str] = Field(default=None, description="remote | hybrid | onsite | unknown")

    # Explainability
    evidence_spans: list[EvidenceSpan] = Field(
        default_factory=list,
        description="All evidence spans extracted. Primary source of truth for explainability."
    )
    realism_notes: list[str] = Field(
        default_factory=list,
        description="Notes about job fit realism for F1-OPT student."
    )

    # Raw signals (legacy compat)
    raw_signals: dict = Field(default_factory=dict)
