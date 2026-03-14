"""
Scoring Engine v1 — Phase 4.

Computes a multi-dimensional, explainable score for a job against
a user's resume portfolio and preferences.

Dimensions:
  Eligibility (weight: 0.40) — Can I even apply? Sponsor, level, experience
  TechFit     (weight: 0.35) — Do I have the skills? Skill coverage + domain
  Relevance   (weight: 0.25) — Does my background align with job family?
  Risk        (modifier)     — Penalty multiplier for red flags

Final score = (eligibility*0.40 + tech_fit*0.35 + relevance*0.25) * (1 - risk_penalty)

Design:
  - Deterministic, rule-based v1
  - All weights are named constants — easy to tune
  - Each dimension is independently testable
  - For F1-OPT users: sponsor_fit dominates eligibility
"""
from __future__ import annotations

from core.schemas.scoring import (
    EligibilityScore, TechFitScore, ProjectRelevanceScore, RiskPenalty,
    SCORING_VERSION,
)
from core.schemas.extraction import ExtractionResult, SponsorDecision
from core.schemas.user import UserPreferences

# ------------------------------------------------------------------ #
#  Weight constants — easy to tune                                     #
# ------------------------------------------------------------------ #
W_ELIGIBILITY = 0.40
W_TECH_FIT = 0.35
W_RELEVANCE = 0.25

# Eligibility sub-weights
W_SPONSOR = 0.60
W_LEVEL = 0.20
W_EXPERIENCE = 0.12
W_EDUCATION = 0.08

# TechFit sub-weights
W_REQUIRED_SKILLS = 0.55
W_PREFERRED_SKILLS = 0.20
W_DOMAIN = 0.25

# Risk penalty thresholds
RISK_SPONSOR_UNCLEAR = 0.08
RISK_RED_FLAGS = 0.15
RISK_SEVERE_MISMATCH = 0.20


def compute_eligibility(
    extraction: ExtractionResult,
    resume_features: dict,
    prefs: UserPreferences,
) -> EligibilityScore:
    """
    Compute eligibility score.

    For F1-OPT users (require_sponsorship=True):
      - Sponsor DENIED → hard block (score near 0)
      - Sponsor UNCLEAR → moderate penalty
      - Sponsor CONFIRMED → full score
    """
    # --- Sponsor fit ---
    sponsor_fit, sponsor_reason, is_hard_blocked, hard_block_reason = _score_sponsor(
        extraction, prefs
    )

    # If hard blocked, short-circuit
    if is_hard_blocked:
        return EligibilityScore(
            score=0.05,
            sponsor_fit=0.0,
            level_fit=0.5,
            experience_fit=0.5,
            education_fit=0.5,
            sponsor_reason=sponsor_reason,
            is_hard_blocked=True,
            hard_block_reason=hard_block_reason,
        )

    # --- Level fit ---
    level_fit, level_reason = _score_level(extraction, prefs)

    # --- Experience fit ---
    exp_fit, exp_reason = _score_experience(extraction, resume_features)

    # --- Education fit ---
    edu_fit = _score_education(extraction, resume_features)

    # Weighted eligibility
    raw = (
        sponsor_fit * W_SPONSOR
        + level_fit * W_LEVEL
        + exp_fit * W_EXPERIENCE
        + edu_fit * W_EDUCATION
    )

    return EligibilityScore(
        score=round(raw, 4),
        sponsor_fit=round(sponsor_fit, 4),
        level_fit=round(level_fit, 4),
        experience_fit=round(exp_fit, 4),
        education_fit=round(edu_fit, 4),
        sponsor_reason=sponsor_reason,
        level_reason=level_reason,
        experience_reason=exp_reason,
        is_hard_blocked=False,
    )


def compute_tech_fit(
    extraction: ExtractionResult,
    resume_features: dict,
) -> TechFitScore:
    """
    Compute technical fit between job requirements and resume skills.

    resume_features: dict with keys 'skills', 'languages', 'frameworks', 'domains'
    """
    resume_skills_raw = (
        resume_features.get("skills", [])
        + resume_features.get("languages", [])
        + resume_features.get("frameworks", [])
    )
    resume_skills = {s.lower() for s in resume_skills_raw}
    resume_domains = {d.lower() for d in resume_features.get("domains", [])}

    # Required skills coverage
    required = [s.lower() for s in extraction.required_skills]
    matched_req = [s for s in required if s in resume_skills]
    missed_req = [s for s in required if s not in resume_skills]

    req_coverage = len(matched_req) / max(len(required), 1)

    # Preferred skills overlap
    preferred = [s.lower() for s in extraction.preferred_skills]
    matched_pref = [s for s in preferred if s in resume_skills]
    pref_overlap = len(matched_pref) / max(len(preferred), 1) if preferred else 0.5  # neutral if no preferred

    # Domain alignment
    job_domains = {d.lower() for d in extraction.domains}
    matched_domains_set = resume_domains & job_domains
    domain_alignment = len(matched_domains_set) / max(len(job_domains), 1) if job_domains else 0.5

    raw = (
        req_coverage * W_REQUIRED_SKILLS
        + pref_overlap * W_PREFERRED_SKILLS
        + domain_alignment * W_DOMAIN
    )

    return TechFitScore(
        score=round(raw, 4),
        required_skills_coverage=round(req_coverage, 4),
        preferred_skills_overlap=round(pref_overlap, 4),
        domain_alignment=round(domain_alignment, 4),
        matched_required=[s for s in matched_req][:10],
        missed_required=missed_req[:10],
        matched_preferred=[s for s in matched_pref][:10],
        matched_domains=sorted(matched_domains_set),
    )


def compute_project_relevance(
    extraction: ExtractionResult,
    resume_variant: str,
    resume_domains: list[str],
) -> ProjectRelevanceScore:
    """
    Compute project relevance: does the resume variant match the job family?

    Job family → best resume variant mapping:
      ml       → ml resume
      data     → data resume
      systems  → systems resume
      swe      → swe resume
      (others) → swe resume (default)
    """
    job_family = extraction.job_family or "swe"

    # Variant match score
    variant_map = {"ml": "ml", "data": "data", "systems": "systems", "swe": "swe"}
    expected_variant = variant_map.get(job_family, "swe")

    if resume_variant == expected_variant:
        variant_alignment = 1.0
        reason = f"Resume variant '{resume_variant}' matches job family '{job_family}'"
    elif resume_variant == "swe" and job_family in ("swe", "ml", "data"):
        variant_alignment = 0.7
        reason = f"SWE resume partially matches '{job_family}' role"
    else:
        variant_alignment = 0.4
        reason = f"Resume variant '{resume_variant}' is a weak match for job family '{job_family}'"

    # Domain overlap
    resume_dom_set = {d.lower() for d in resume_domains}
    job_dom_set = {d.lower() for d in extraction.domains}
    overlap = len(resume_dom_set & job_dom_set) / max(len(job_dom_set), 1) if job_dom_set else 0.5

    # Job family match (binary: does job family match what this resume is designed for?)
    job_family_match = variant_alignment  # use same signal

    raw = job_family_match * 0.50 + overlap * 0.30 + variant_alignment * 0.20

    return ProjectRelevanceScore(
        score=round(raw, 4),
        job_family_match=round(job_family_match, 4),
        domain_overlap=round(overlap, 4),
        variant_alignment=round(variant_alignment, 4),
        reason=reason,
    )


def compute_risk_penalty(
    extraction: ExtractionResult,
    eligibility: EligibilityScore,
) -> RiskPenalty:
    """
    Compute risk penalty.
    Penalties are additive, capped at 0.50 total.
    """
    penalty = 0.0
    reasons: list[str] = []
    sponsor_unclear = False
    has_red_flags = False
    severe_mismatch = False
    low_quality = False

    # Sponsor unclear penalty
    if extraction.sponsor.decision == SponsorDecision.UNCLEAR:
        penalty += RISK_SPONSOR_UNCLEAR
        sponsor_unclear = True
        reasons.append("Sponsorship status unclear — added caution penalty")

    # Red flags penalty
    if extraction.red_flags:
        penalty += RISK_RED_FLAGS
        has_red_flags = True
        reasons.extend(extraction.red_flags[:2])

    # Severe mismatch (e.g., intern resume for senior job)
    if eligibility.level_fit < 0.3:
        penalty += RISK_SEVERE_MISMATCH
        severe_mismatch = True
        reasons.append("Level mismatch — role may be out of range")

    # Low quality post (missing key fields)
    if not extraction.required_skills and not extraction.tech_stack:
        penalty += 0.05
        low_quality = True
        reasons.append("Job posting has limited technical detail")

    final_penalty = min(penalty, 0.50)

    return RiskPenalty(
        penalty=round(final_penalty, 4),
        sponsor_unclear=sponsor_unclear,
        has_red_flags=has_red_flags,
        severe_mismatch=severe_mismatch,
        low_quality_post=low_quality,
        reasons=reasons,
    )


def compute_overall_score(
    eligibility: EligibilityScore,
    tech_fit: TechFitScore,
    project_relevance: ProjectRelevanceScore,
    risk: RiskPenalty,
) -> float:
    """Combine dimension scores into a final 0-1 overall score."""
    if eligibility.is_hard_blocked:
        return 0.05

    raw = (
        eligibility.score * W_ELIGIBILITY
        + tech_fit.score * W_TECH_FIT
        + project_relevance.score * W_RELEVANCE
    )

    # Apply risk penalty
    penalized = raw * (1.0 - risk.penalty)
    return round(max(0.0, min(1.0, penalized)), 4)


# ------------------------------------------------------------------
# Internal helpers
# ------------------------------------------------------------------

def _score_sponsor(
    extraction: ExtractionResult,
    prefs: UserPreferences,
) -> tuple[float, str, bool, str | None]:
    """Returns (sponsor_fit, reason, is_hard_blocked, hard_block_reason)"""
    if not prefs.require_sponsorship:
        return 1.0, "Sponsorship not required by user", False, None

    decision = extraction.sponsor.decision
    confidence = extraction.sponsor.confidence

    if decision == SponsorDecision.NO:
        reason = extraction.sponsor.notes or "Sponsorship denied"
        return 0.0, reason, True, reason

    if decision == SponsorDecision.YES:
        # Scale by confidence
        sponsor_fit = 0.80 + 0.20 * confidence
        return round(sponsor_fit, 4), "Sponsorship available", False, None

    # UNCLEAR
    # For F1-OPT: no explicit confirm = risky
    sponsor_fit = 0.45
    reason = "No explicit sponsorship signal — risk for F1-OPT"
    return sponsor_fit, reason, False, None


def _score_level(
    extraction: ExtractionResult,
    prefs: UserPreferences,
) -> tuple[float, str]:
    """Score level fit against user's target job types."""
    from core.schemas.job import JobLevel, JobType

    job_type = extraction.job_type
    job_level = extraction.level
    target_types = [t.lower() for t in (prefs.target_job_types or [])]

    if job_type.value in target_types:
        return 1.0, f"Job type '{job_type.value}' matches target"

    # Partial matches
    if "intern" in target_types and job_level == JobLevel.INTERN:
        return 0.9, "Level matches intern target"
    if "new_grad" in target_types and job_level in (JobLevel.ENTRY, JobLevel.INTERN):
        return 0.85, "Level compatible with new grad target"
    if job_type.value == "unknown" or job_level.value == "unknown":
        return 0.6, "Level not specified in job posting"

    # Senior role for intern/new grad target
    if job_level == JobLevel.SENIOR and all(t in ("intern", "new_grad") for t in target_types):
        return 0.15, f"Senior role — unlikely fit for {', '.join(target_types)} target"

    return 0.5, f"Level '{job_level.value}' partially matches targets"


def _score_experience(
    extraction: ExtractionResult,
    resume_features: dict,
) -> tuple[float, str]:
    """Score experience fit."""
    min_years = extraction.min_experience_years
    resume_years = resume_features.get("total_experience_years")

    if min_years is None:
        return 0.7, "No experience requirement specified"

    if min_years == 0:
        return 1.0, "No minimum experience required"

    if resume_years is None:
        # Can't assess — give partial credit
        if min_years <= 2:
            return 0.7, f"Requires {min_years}yr — resume experience unknown, likely feasible for intern/new grad"
        return 0.5, f"Requires {min_years}yr — resume experience unknown"

    if resume_years >= min_years:
        return 1.0, f"Meets {min_years}yr requirement (have {resume_years:.1f}yr)"

    ratio = resume_years / min_years
    if ratio >= 0.7:
        return 0.7, f"Close to {min_years}yr requirement (have {resume_years:.1f}yr)"
    if ratio >= 0.5:
        return 0.4, f"Below {min_years}yr requirement (have {resume_years:.1f}yr)"

    return 0.15, f"Significantly below {min_years}yr requirement (have {resume_years:.1f}yr)"


def _score_education(
    extraction: ExtractionResult,
    resume_features: dict,
) -> float:
    """Score education fit."""
    required_edu = extraction.experience.education_level if extraction.experience else None
    resume_edu = resume_features.get("education_level")

    if not required_edu:
        return 0.8  # No requirement = mostly fine

    level_rank = {"associates": 1, "bs": 2, "ms": 3, "phd": 4}
    req_rank = level_rank.get(required_edu, 2)
    res_rank = level_rank.get(resume_edu, 2) if resume_edu else 2  # assume BS if unknown

    if res_rank >= req_rank:
        return 1.0
    if res_rank == req_rank - 1:
        return 0.7  # One level below — possible
    return 0.3  # Significantly below
