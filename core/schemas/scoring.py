"""
Scoring schema contracts — Phase 4.

Classification: Qualified / Stretch / Low Chance
Scoring dimensions: Eligibility + TechFit + ProjectRelevance - RiskPenalty
Resume routing: per-resume route scores + best_resume selection

Schema v2.0 — Phase 4.
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum

SCORING_SCHEMA_VERSION = "2.0"
SCORING_VERSION = "0.4"
CLASSIFIER_VERSION = "0.4"


class ClassificationLabel(str, Enum):
    QUALIFIED = "Qualified"        # Strong fit, apply immediately
    STRETCH = "Stretch"            # Possible fit, worth trying
    LOW_CHANCE = "Low Chance"      # Poor fit or hard restriction
    BLOCKED = "Blocked"            # Hard block: sponsor denied, clearance, etc.


class EligibilityScore(BaseModel):
    """
    Eligibility: Can this person even apply?
    Score 0.0-1.0. Heavily weighted on sponsor status.
    """
    score: float = Field(ge=0.0, le=1.0, default=0.0)

    # Sub-scores (used for explanation)
    sponsor_fit: float = Field(ge=0.0, le=1.0, default=0.0)
    level_fit: float = Field(ge=0.0, le=1.0, default=0.0)
    experience_fit: float = Field(ge=0.0, le=1.0, default=0.0)
    education_fit: float = Field(ge=0.0, le=1.0, default=0.0)

    # Reasons
    sponsor_reason: Optional[str] = None
    level_reason: Optional[str] = None
    experience_reason: Optional[str] = None

    # Hard block flag
    is_hard_blocked: bool = False
    hard_block_reason: Optional[str] = None


class TechFitScore(BaseModel):
    """
    Technical fit: How well does the resume match the JD requirements?
    Score 0.0-1.0.
    """
    score: float = Field(ge=0.0, le=1.0, default=0.0)

    required_skills_coverage: float = Field(ge=0.0, le=1.0, default=0.0)
    preferred_skills_overlap: float = Field(ge=0.0, le=1.0, default=0.0)
    domain_alignment: float = Field(ge=0.0, le=1.0, default=0.0)

    matched_required: list[str] = Field(default_factory=list)
    missed_required: list[str] = Field(default_factory=list)
    matched_preferred: list[str] = Field(default_factory=list)
    matched_domains: list[str] = Field(default_factory=list)


class ProjectRelevanceScore(BaseModel):
    """
    Project/experience relevance: Does the resume's experience align with job family?
    Score 0.0-1.0.
    """
    score: float = Field(ge=0.0, le=1.0, default=0.0)

    job_family_match: float = Field(ge=0.0, le=1.0, default=0.0)
    domain_overlap: float = Field(ge=0.0, le=1.0, default=0.0)
    variant_alignment: float = Field(ge=0.0, le=1.0, default=0.0)  # resume variant vs job_family

    reason: Optional[str] = None


class RiskPenalty(BaseModel):
    """
    Risk penalty: Factors that reduce the overall score.
    Penalty 0.0-1.0. Applied as: final = raw * (1 - penalty)
    """
    penalty: float = Field(ge=0.0, le=1.0, default=0.0)

    sponsor_unclear: bool = False
    low_quality_post: bool = False
    has_red_flags: bool = False
    severe_mismatch: bool = False

    reasons: list[str] = Field(default_factory=list)


class ResumeRouteScore(BaseModel):
    """Score of a single resume variant for a specific job."""
    resume_id: str
    resume_variant: str

    overall_route_score: float = Field(ge=0.0, le=1.0)
    tech_fit: TechFitScore = Field(default_factory=TechFitScore)
    project_relevance: ProjectRelevanceScore = Field(default_factory=ProjectRelevanceScore)

    reasoning: str = ""


class ExplanationPayload(BaseModel):
    """
    Human-readable explanation of the scoring decision.
    Used by UI and digest generation.
    """
    # Top-level decision
    classification: ClassificationLabel
    classification_reason: str

    # Sponsor
    sponsor_verdict: str       # "Will NOT sponsor", "Will sponsor", "Unknown — check manually"
    sponsor_confidence_pct: int  # 0-100
    sponsor_notes: Optional[str] = None

    # Strengths
    top_reasons: list[str] = Field(default_factory=list)        # Why apply / why it's good
    missing_skills: list[str] = Field(default_factory=list)     # Skills gap
    weak_areas: list[str] = Field(default_factory=list)         # General weakness

    # Red flags
    red_flags: list[str] = Field(default_factory=list)

    # Resume routing
    best_resume_variant: Optional[str] = None
    best_resume_reason: str = ""

    # Caution notes
    caution_notes: list[str] = Field(default_factory=list)


class ScoringResult(BaseModel):
    """
    Full scoring result for a job.

    Schema v2.0 — Phase 4.
    """
    schema_version: str = Field(default=SCORING_SCHEMA_VERSION)
    scoring_version: str = Field(default=SCORING_VERSION)
    classifier_version: str = Field(default=CLASSIFIER_VERSION)

    job_id: str
    user_id: str = "default"
    scored_at: datetime = Field(default_factory=datetime.utcnow)

    # Final outputs (what the user cares about)
    classification: ClassificationLabel
    overall_score: float = Field(ge=0.0, le=1.0)
    worth_applying: bool = False

    # Score dimensions
    eligibility: EligibilityScore
    tech_fit: TechFitScore          # Best resume's tech fit
    project_relevance: ProjectRelevanceScore
    risk: RiskPenalty

    # Resume routing
    resume_routes: list[ResumeRouteScore] = Field(default_factory=list)
    best_resume_id: Optional[str] = None
    best_resume_variant: Optional[str] = None

    # Explanation
    explanation: ExplanationPayload

    # Legacy compatibility
    total_score: float = Field(ge=0.0, le=1.0, default=0.0)
    priority: str = "normal"   # high | normal | low


# Backwards compat alias
ScoreResult = ScoringResult
