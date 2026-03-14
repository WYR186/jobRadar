"""
Sponsor Detection Pipeline — Phase 3.

Takes output from SponsorExtractor and produces a final SponsorDetectionResult
with decision, confidence, and evidence.

Decision logic:
  DENY signals take priority. Hierarchy:
    1. Clearance required         → NO  (confidence: max of matched signals)
    2. Citizenship required       → NO  (confidence: max of matched signals)
    3. Explicit deny language     → NO  (confidence: max of matched signals)
    4. Explicit confirm language  → YES (confidence: max of matched signals)
    5. No signals found           → UNCLEAR (confidence: 0.50)

Confidence calibration:
  - Multiple deny signals: confidence = min(max_conf + 0.05 * (count-1), 0.99)
  - Single deny signal: confidence = matched pattern confidence
  - Confirm signals: confidence = max matched confidence
  - No signals: 0.50

Red flags for international students:
  - Any DENY signal
  - Clearance required
  - Citizenship required
  - "no CPT/OPT" language
"""
from __future__ import annotations

from core.schemas.extraction import (
    SponsorDecision, SponsorDetectionResult, WorkAuthSignal, WorkAuthSignalType,
    EvidenceSpan
)
from core.schemas.job import SponsorshipStatus


def build_sponsor_result(
    work_auth_signals: list[WorkAuthSignal],
    deny_matches: list[str],
    confirm_matches: list[str],
    clearance_matches: list[str],
) -> SponsorDetectionResult:
    """
    Aggregate raw signals into a final SponsorDetectionResult.
    Called by the extraction pipeline after SponsorExtractor runs.
    """
    restrictive = [s for s in work_auth_signals if s.is_restrictive]
    positive = [s for s in work_auth_signals if not s.is_restrictive
                and s.signal_type == WorkAuthSignalType.SPONSOR_CONFIRM]

    clearance_signals = [
        s for s in restrictive
        if s.signal_type == WorkAuthSignalType.CLEARANCE_REQUIRED
    ]
    citizenship_signals = [
        s for s in restrictive
        if s.signal_type == WorkAuthSignalType.CITIZENSHIP_REQUIRED
    ]
    deny_signals = [
        s for s in restrictive
        if s.signal_type == WorkAuthSignalType.SPONSOR_DENY
    ]

    # --- Decision tree ---

    if clearance_signals:
        decision = SponsorDecision.NO
        confidence = _boosted_confidence([s.confidence for s in clearance_signals])
        notes = _build_notes("clearance", clearance_signals, deny_signals, confirm_matches)

    elif citizenship_signals:
        decision = SponsorDecision.NO
        confidence = _boosted_confidence([s.confidence for s in citizenship_signals])
        notes = _build_notes("citizenship", [], citizenship_signals, confirm_matches)

    elif deny_signals:
        decision = SponsorDecision.NO
        confidence = _boosted_confidence([s.confidence for s in deny_signals])
        notes = _build_notes("deny", deny_signals, [], confirm_matches)

    elif positive:
        decision = SponsorDecision.YES
        confidence = _boosted_confidence([s.confidence for s in positive])
        notes = _build_notes("confirm", [], [], confirm_matches)

    else:
        decision = SponsorDecision.UNCLEAR
        confidence = 0.50
        notes = "No explicit sponsorship signals found. Recommend checking company history."

    return SponsorDetectionResult(
        decision=decision,
        confidence=confidence,
        signals=work_auth_signals,
        deny_signals=deny_matches,
        confirm_signals=confirm_matches,
        clearance_signals=clearance_matches,
        notes=notes,
    )


def sponsor_decision_to_status(decision: SponsorDecision) -> SponsorshipStatus:
    """Convert SponsorDecision → SponsorshipStatus for CanonicalJob compatibility."""
    return {
        SponsorDecision.YES: SponsorshipStatus.CONFIRMED,
        SponsorDecision.NO: SponsorshipStatus.DENIED,
        SponsorDecision.UNCLEAR: SponsorshipStatus.UNKNOWN,
    }[decision]


def build_red_flags(
    work_auth_signals: list[WorkAuthSignal],
    clearance_matches: list[str],
) -> list[str]:
    """Build human-readable red flag list for international students."""
    flags: list[str] = []

    types_found = {s.signal_type for s in work_auth_signals if s.is_restrictive}

    if WorkAuthSignalType.CLEARANCE_REQUIRED in types_found:
        flags.append("Security clearance required — not available to F1-OPT students")
    if WorkAuthSignalType.CITIZENSHIP_REQUIRED in types_found:
        flags.append("US citizenship required")
    if WorkAuthSignalType.SPONSOR_DENY in types_found:
        flags.append("Explicit sponsorship denial in JD")
    if WorkAuthSignalType.NO_CPT_OPT in types_found:
        flags.append("No CPT/OPT explicitly stated")

    return flags


def _boosted_confidence(confidences: list[float]) -> float:
    """Boost confidence when multiple signals confirm the same conclusion."""
    if not confidences:
        return 0.50
    base = max(confidences)
    boost = 0.04 * (len(confidences) - 1)
    return min(base + boost, 0.99)


def _build_notes(
    reason: str,
    primary_signals: list[WorkAuthSignal],
    secondary_signals: list[WorkAuthSignal],
    confirm_matches: list[str],
) -> str:
    if reason == "clearance":
        count = len(primary_signals)
        return f"Security clearance required ({count} signal{'s' if count > 1 else ''}). Effectively unavailable to F1-OPT students."

    if reason == "citizenship":
        return "US citizenship or permanent residency required. Not eligible for F1-OPT."

    if reason == "deny":
        count = len(primary_signals)
        return f"Explicit sponsorship denial found ({count} signal{'s' if count > 1 else ''}). Company states they will not provide visa sponsorship."

    if reason == "confirm":
        if confirm_matches:
            sample = confirm_matches[0][:80]
            return f"Sponsorship confirmed. Evidence: \"{sample}\""
        return "Sponsorship signals found."

    return "No explicit signals found."
