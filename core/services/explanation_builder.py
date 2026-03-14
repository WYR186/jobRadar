"""
Explanation Builder v1 — Phase 4.

Converts scoring data into human-readable explanations for UI and digests.

Output format: ExplanationPayload
  - classification + reason
  - sponsor verdict (plain language)
  - top reasons to apply / not apply
  - missing skills
  - red flags
  - best resume rationale
  - caution notes
"""
from __future__ import annotations

from core.schemas.scoring import (
    ClassificationLabel, EligibilityScore, TechFitScore,
    ProjectRelevanceScore, RiskPenalty, ExplanationPayload,
)
from core.schemas.extraction import ExtractionResult, SponsorDecision


def build_explanation(
    classification: ClassificationLabel,
    classification_reason: str,
    overall_score: float,
    eligibility: EligibilityScore,
    tech_fit: TechFitScore,
    project_relevance: ProjectRelevanceScore,
    risk: RiskPenalty,
    extraction: ExtractionResult,
    best_resume_variant: str | None,
    best_resume_reason: str,
) -> ExplanationPayload:
    """Build the full explanation payload."""

    # Sponsor verdict
    sponsor_verdict, sponsor_conf_pct = _build_sponsor_verdict(extraction)

    # Top reasons
    top_reasons = _build_top_reasons(
        classification, eligibility, tech_fit, project_relevance, extraction
    )

    # Missing / weak areas
    missing_skills = tech_fit.missed_required[:5]
    weak_areas = _build_weak_areas(eligibility, tech_fit, extraction)

    # Caution notes
    caution_notes = _build_caution_notes(classification, risk, extraction)

    return ExplanationPayload(
        classification=classification,
        classification_reason=classification_reason,
        sponsor_verdict=sponsor_verdict,
        sponsor_confidence_pct=sponsor_conf_pct,
        sponsor_notes=extraction.sponsor.notes,
        top_reasons=top_reasons,
        missing_skills=missing_skills,
        weak_areas=weak_areas,
        red_flags=extraction.red_flags,
        best_resume_variant=best_resume_variant,
        best_resume_reason=best_resume_reason,
        caution_notes=caution_notes,
    )


def _build_sponsor_verdict(extraction: ExtractionResult) -> tuple[str, int]:
    """Return (verdict_text, confidence_pct)"""
    decision = extraction.sponsor.decision
    conf_pct = int(extraction.sponsor.confidence * 100)

    if decision == SponsorDecision.YES:
        return f"Will sponsor (confidence: {conf_pct}%)", conf_pct
    if decision == SponsorDecision.NO:
        return f"Will NOT sponsor (confidence: {conf_pct}%)", conf_pct
    return f"Sponsorship unknown — verify manually (confidence: {conf_pct}%)", conf_pct


def _build_top_reasons(
    classification: ClassificationLabel,
    eligibility: EligibilityScore,
    tech_fit: TechFitScore,
    project_relevance: ProjectRelevanceScore,
    extraction: ExtractionResult,
) -> list[str]:
    reasons: list[str] = []

    # Positive signals
    if extraction.sponsor.decision == SponsorDecision.YES:
        reasons.append(f"Sponsorship confirmed ({int(extraction.sponsor.confidence * 100)}% confidence)")

    if tech_fit.matched_required:
        n = len(tech_fit.matched_required)
        total = n + len(tech_fit.missed_required)
        reasons.append(f"Matches {n}/{total} required skills: {', '.join(tech_fit.matched_required[:4])}")

    if tech_fit.matched_domains:
        reasons.append(f"Domain alignment: {', '.join(tech_fit.matched_domains)}")

    if eligibility.level_reason and eligibility.level_fit >= 0.8:
        reasons.append(eligibility.level_reason)

    if project_relevance.score >= 0.7:
        reasons.append(project_relevance.reason or "Strong resume-job family alignment")

    # Limit to top 4
    return reasons[:4]


def _build_weak_areas(
    eligibility: EligibilityScore,
    tech_fit: TechFitScore,
    extraction: ExtractionResult,
) -> list[str]:
    areas: list[str] = []

    if extraction.sponsor.decision == SponsorDecision.UNCLEAR:
        areas.append("Sponsorship status unclear — check company website")

    if eligibility.experience_fit < 0.5 and eligibility.experience_reason:
        areas.append(eligibility.experience_reason)

    if tech_fit.required_skills_coverage < 0.5 and tech_fit.missed_required:
        areas.append(f"Missing required skills: {', '.join(tech_fit.missed_required[:3])}")

    if eligibility.level_fit < 0.5 and eligibility.level_reason:
        areas.append(eligibility.level_reason)

    return areas[:3]


def _build_caution_notes(
    classification: ClassificationLabel,
    risk: RiskPenalty,
    extraction: ExtractionResult,
) -> list[str]:
    notes: list[str] = []

    if classification == ClassificationLabel.STRETCH:
        notes.append("Stretch role — apply selectively, tailor cover letter")

    if risk.sponsor_unclear:
        notes.append("No explicit sponsorship mention — check recruiter notes or company policy")

    if risk.low_quality_post:
        notes.append("Job posting lacks technical detail — may need more research")

    if extraction.realism_notes:
        notes.extend(extraction.realism_notes[:2])

    return notes[:3]
