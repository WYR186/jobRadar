"""
Classification Engine v1 — Phase 4.

Classifies a job into: Qualified / Stretch / Low Chance / Blocked

Decision rules (in priority order):
  1. BLOCKED:    hard restriction exists (sponsor denied, clearance, citizenship)
  2. LOW CHANCE: overall_score < 0.30 OR severe mismatch
  3. QUALIFIED:  overall_score >= 0.65 AND eligibility >= 0.60 AND not unclear sponsor
  4. STRETCH:    everything else (0.30-0.64 range, or uncertain sponsor)

Classification is NOT a pure threshold — it considers multiple signals:
  - Hard blocks always → BLOCKED
  - Sponsor UNCLEAR with low score → LOW CHANCE (too risky for F1-OPT)
  - Good tech fit but no sponsor confirm → STRETCH (not QUALIFIED)
  - High score + confirmed sponsor → QUALIFIED
"""
from __future__ import annotations

from core.schemas.scoring import (
    ClassificationLabel, EligibilityScore, TechFitScore,
    ProjectRelevanceScore, RiskPenalty,
)
from core.schemas.extraction import ExtractionResult, SponsorDecision

# Classification thresholds
QUALIFIED_MIN_OVERALL = 0.60
QUALIFIED_MIN_ELIGIBILITY = 0.55
STRETCH_MIN_OVERALL = 0.30
LOW_CHANCE_MAX_OVERALL = 0.30


def classify(
    overall_score: float,
    eligibility: EligibilityScore,
    tech_fit: TechFitScore,
    risk: RiskPenalty,
    extraction: ExtractionResult,
) -> tuple[ClassificationLabel, str]:
    """
    Classify a job. Returns (label, reason).

    Priority:
      1. Hard blocks → BLOCKED
      2. Score-based rules → LOW_CHANCE / QUALIFIED / STRETCH
    """
    # Rule 1: Hard block
    if eligibility.is_hard_blocked:
        reason = eligibility.hard_block_reason or "Hard restriction prevents application"
        return ClassificationLabel.BLOCKED, reason

    # Rule 2: Red flags (clearance, citizenship denial)
    if risk.has_red_flags and extraction.red_flags:
        # Check if the red flags are hard blocks
        hard_flag_keywords = ["clearance", "citizenship required", "denial"]
        for flag in extraction.red_flags:
            if any(kw in flag.lower() for kw in hard_flag_keywords):
                return ClassificationLabel.BLOCKED, flag

    # Rule 3: Very low score
    if overall_score < LOW_CHANCE_MAX_OVERALL:
        return ClassificationLabel.LOW_CHANCE, f"Overall score too low ({overall_score:.0%})"

    # Rule 4: Sponsor unclear + low score = LOW CHANCE for F1-OPT
    if extraction.sponsor.decision == SponsorDecision.UNCLEAR and overall_score < 0.45:
        return ClassificationLabel.LOW_CHANCE, "Sponsor unclear and weak fit — too risky for F1-OPT"

    # Rule 5: QUALIFIED — all conditions must be met
    if (
        overall_score >= QUALIFIED_MIN_OVERALL
        and eligibility.score >= QUALIFIED_MIN_ELIGIBILITY
        and extraction.sponsor.decision != SponsorDecision.NO
        and not risk.has_red_flags
    ):
        if extraction.sponsor.decision == SponsorDecision.YES:
            return ClassificationLabel.QUALIFIED, "Strong fit with confirmed sponsorship"
        elif overall_score >= 0.70:
            return ClassificationLabel.QUALIFIED, "Strong fit — verify sponsorship before applying"
        else:
            return ClassificationLabel.QUALIFIED, f"Good fit ({overall_score:.0%}) — sponsor unconfirmed"

    # Rule 6: STRETCH — possible but uncertain
    stretch_reason = _build_stretch_reason(overall_score, eligibility, extraction)
    return ClassificationLabel.STRETCH, stretch_reason


def _build_stretch_reason(
    overall_score: float,
    eligibility: EligibilityScore,
    extraction: ExtractionResult,
) -> str:
    parts = []

    if extraction.sponsor.decision == SponsorDecision.UNCLEAR:
        parts.append("sponsor unconfirmed")
    if eligibility.score < 0.55:
        parts.append("eligibility concerns")
    if overall_score >= 0.45:
        parts.append(f"reasonable skill fit ({overall_score:.0%})")
    else:
        parts.append(f"weak skill fit ({overall_score:.0%})")

    return "Stretch — " + ", ".join(parts) if parts else "Stretch — borderline fit"
