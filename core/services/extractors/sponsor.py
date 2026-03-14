"""
Sponsor / Visa / Work Authorization extractor.

This is the most critical extractor for JobRadar's core value prop.

Signal taxonomy:
  DENY:     will not sponsor, cannot sponsor, must be citizen, etc.
  CONFIRM:  will sponsor, sponsorship available, H1B sponsor, etc.
  CLEARANCE: security clearance, TS/SCI, secret clearance, ITAR, EAR
  CITIZENSHIP: must be US citizen, citizens only, GC required
  NO_CPT_OPT: no CPT, no OPT, no student visa
  WORK_AUTH: must be authorized to work (ambiguous — sometimes just legal boilerplate)
  EEO: equal opportunity employer (neutral — does NOT mean they sponsor)
"""
from __future__ import annotations

import re
from core.services.extractors.base import BaseExtractor
from core.schemas.extraction import (
    EvidenceSpan, WorkAuthSignal, WorkAuthSignalType,
    SponsorDecision, SponsorDetectionResult
)


# ------------------------------------------------------------------ #
#  Pattern definitions                                                 #
# ------------------------------------------------------------------ #

# DENY — strong signals that sponsorship will NOT happen
_DENY_PATTERNS = [
    (r"will\s+not\s+(be\s+able\s+to\s+)?sponsor", 0.95),
    (r"cannot\s+(provide\s+)?(?:visa\s+)?sponsor", 0.95),
    (r"does?\s+not\s+(?:provide\s+)?(?:visa\s+)?sponsor", 0.95),
    (r"no\s+(?:visa\s+)?sponsorship\s+(?:is\s+)?(?:available|provided|offered)", 0.92),
    (r"sponsorship\s+(?:is\s+)?not\s+(?:available|provided|offered)", 0.92),
    (r"not\s+eligible\s+for\s+(?:visa\s+)?sponsorship", 0.90),
    (r"unable\s+to\s+(?:provide\s+)?(?:visa\s+)?sponsor", 0.90),
    (r"do\s+not\s+sponsor", 0.95),
    (r"no\s+h.?1.?b", 0.92),
    (r"no\s+opt\b", 0.88),
    (r"no\s+cpt\b", 0.88),
    (r"no\s+(?:work\s+)?visa\s+support", 0.88),
    (r"must\s+not\s+require\s+(?:work\s+)?(?:visa\s+)?sponsorship", 0.90),
    (r"applicants?\s+must\s+be\s+(?:currently\s+)?authorized", 0.70),  # ambiguous
]

# CONFIRM — signals that sponsorship IS available
_CONFIRM_PATTERNS = [
    (r"(?:will|can|do)\s+sponsor\s+(?:work\s+)?visa", 0.90),
    (r"visa\s+sponsorship\s+(?:is\s+)?(?:available|provided|offered)", 0.90),
    (r"(?:we\s+)?(?:provide|offer|support)\s+(?:visa\s+)?(?:h.?1.?b\s+)?sponsorship", 0.88),
    (r"sponsorship\s+(?:is\s+)?available", 0.85),
    (r"immigration\s+(?:sponsorship|support|assistance)", 0.85),
    (r"h.?1.?b\s+(?:visa\s+)?transfer", 0.82),
    (r"we\s+support\s+(?:your\s+)?(?:immigration|visa)", 0.82),
    (r"open\s+to\s+(?:sponsoring|sponsorship)", 0.80),
    (r"eligible\s+for\s+(?:work\s+)?visa\s+sponsorship", 0.85),
]

# CLEARANCE — effectively deny for F1-OPT (clearance requires citizenship usually)
_CLEARANCE_PATTERNS = [
    (r"(?:active\s+)?(?:secret|top\s+secret|ts\/sci|sci)\s+clearance", 0.97),
    (r"security\s+clearance\s+(?:is\s+)?required", 0.95),
    (r"must\s+(?:hold|have|obtain)\s+(?:a\s+)?(?:security|secret|ts)\s+clearance", 0.95),
    (r"department\s+of\s+defense\s+(?:security\s+)?clearance", 0.92),
    (r"\bitar\b", 0.85),
    (r"\bear\b(?:\s+compliance)?", 0.80),
    (r"export\s+control\s+regulations", 0.85),
    (r"defense\s+contractor", 0.70),
    (r"classified\s+(?:information|environment|work)", 0.88),
]

# CITIZENSHIP — require US citizenship (denies F1-OPT)
_CITIZENSHIP_PATTERNS = [
    (r"must\s+be\s+(?:a\s+)?(?:us\s+|u\.s\.\s+)?citizen(?:s?)\b", 0.95),
    (r"(?:us|u\.s\.)\s+citizen(?:ship)?\s+(?:is\s+)?required", 0.95),
    (r"citizens?\s+only", 0.92),
    (r"requires?\s+us\s+citizenship", 0.95),
    (r"must\s+be\s+a\s+permanent\s+resident\s+or\s+citizen", 0.88),
    (r"green\s+card\s+(?:holder\s+)?(?:or\s+citizen\s+)?required", 0.85),
]

# WORK AUTH REQUIRED — often legal boilerplate, not necessarily deny
_WORK_AUTH_PATTERNS = [
    (r"must\s+be\s+(?:legally\s+)?authorized\s+to\s+work\s+in\s+the\s+(?:us|united\s+states)", 0.60),
    (r"eligible\s+to\s+work\s+(?:lawfully\s+)?in\s+the\s+(?:us|united\s+states)", 0.60),
    (r"right\s+to\s+work\s+in\s+the\s+(?:us|united\s+states)", 0.60),
    (r"unrestricted\s+(?:right\s+to\s+work|work\s+authorization)", 0.75),
]

# EEO — neutral signal
_EEO_PATTERNS = [
    (r"equal\s+opportunity\s+employer", 0.30),
    (r"equal\s+employment\s+opportunity", 0.30),
    (r"eoe\b", 0.30),
]


def _compile(patterns: list[tuple[str, float]]) -> list[tuple[re.Pattern, float]]:
    return [(re.compile(p, re.IGNORECASE), conf) for p, conf in patterns]


_DENY_COMPILED = _compile(_DENY_PATTERNS)
_CONFIRM_COMPILED = _compile(_CONFIRM_PATTERNS)
_CLEARANCE_COMPILED = _compile(_CLEARANCE_PATTERNS)
_CITIZENSHIP_COMPILED = _compile(_CITIZENSHIP_PATTERNS)
_WORK_AUTH_COMPILED = _compile(_WORK_AUTH_PATTERNS)


class SponsorExtractor(BaseExtractor):
    """
    Extracts all sponsor / work authorization signals from a JD.

    Priority sections for sponsor scanning:
      1. work_auth  (most reliable — dedicated section)
      2. requirements
      3. misc
      4. full (fallback — scan everything)
    """

    PRIORITY_SECTIONS = ["work_auth", "requirements", "misc", "full"]

    def extract(self, section_map: dict[str, str]) -> tuple[list[EvidenceSpan], dict]:
        text_to_search = self._build_search_text(section_map)

        evidence: list[EvidenceSpan] = []
        work_auth_signals: list[WorkAuthSignal] = []
        deny_matches: list[str] = []
        confirm_matches: list[str] = []
        clearance_matches: list[str] = []

        # --- Deny ---
        for pattern, conf in _DENY_COMPILED:
            for match in pattern.finditer(text_to_search):
                ctx = _context(text_to_search, match, 80)
                section = _find_section(ctx, section_map)
                evidence.append(EvidenceSpan(
                    text=ctx, section=section,
                    signal_type=WorkAuthSignalType.SPONSOR_DENY.value,
                    confidence=conf,
                ))
                work_auth_signals.append(WorkAuthSignal(
                    signal_type=WorkAuthSignalType.SPONSOR_DENY,
                    text=ctx, section=section,
                    is_restrictive=True, confidence=conf,
                ))
                deny_matches.append(match.group(0))

        # --- Clearance ---
        for pattern, conf in _CLEARANCE_COMPILED:
            for match in pattern.finditer(text_to_search):
                ctx = _context(text_to_search, match, 80)
                section = _find_section(ctx, section_map)
                evidence.append(EvidenceSpan(
                    text=ctx, section=section,
                    signal_type=WorkAuthSignalType.CLEARANCE_REQUIRED.value,
                    confidence=conf,
                ))
                work_auth_signals.append(WorkAuthSignal(
                    signal_type=WorkAuthSignalType.CLEARANCE_REQUIRED,
                    text=ctx, section=section,
                    is_restrictive=True, confidence=conf,
                ))
                clearance_matches.append(match.group(0))

        # --- Citizenship ---
        for pattern, conf in _CITIZENSHIP_COMPILED:
            for match in pattern.finditer(text_to_search):
                ctx = _context(text_to_search, match, 80)
                section = _find_section(ctx, section_map)
                evidence.append(EvidenceSpan(
                    text=ctx, section=section,
                    signal_type=WorkAuthSignalType.CITIZENSHIP_REQUIRED.value,
                    confidence=conf,
                ))
                work_auth_signals.append(WorkAuthSignal(
                    signal_type=WorkAuthSignalType.CITIZENSHIP_REQUIRED,
                    text=ctx, section=section,
                    is_restrictive=True, confidence=conf,
                ))
                deny_matches.append(match.group(0))  # citizenship req = effectively deny

        # --- Confirm ---
        for pattern, conf in _CONFIRM_COMPILED:
            for match in pattern.finditer(text_to_search):
                ctx = _context(text_to_search, match, 80)
                section = _find_section(ctx, section_map)
                # Skip if this match is already covered by a deny pattern
                if any(dm.lower() in ctx.lower() for dm in deny_matches):
                    continue
                evidence.append(EvidenceSpan(
                    text=ctx, section=section,
                    signal_type=WorkAuthSignalType.SPONSOR_CONFIRM.value,
                    confidence=conf,
                ))
                work_auth_signals.append(WorkAuthSignal(
                    signal_type=WorkAuthSignalType.SPONSOR_CONFIRM,
                    text=ctx, section=section,
                    is_restrictive=False, confidence=conf,
                ))
                confirm_matches.append(match.group(0))

        # --- Work auth required (ambiguous) ---
        for pattern, conf in _WORK_AUTH_COMPILED:
            for match in pattern.finditer(text_to_search):
                ctx = _context(text_to_search, match, 80)
                section = _find_section(ctx, section_map)
                evidence.append(EvidenceSpan(
                    text=ctx, section=section,
                    signal_type=WorkAuthSignalType.WORK_AUTH_REQUIRED.value,
                    confidence=conf,
                ))
                work_auth_signals.append(WorkAuthSignal(
                    signal_type=WorkAuthSignalType.WORK_AUTH_REQUIRED,
                    text=ctx, section=section,
                    is_restrictive=False, confidence=conf,  # ambiguous
                ))

        return evidence, {
            "work_auth_signals": work_auth_signals,
            "deny_matches": list(set(deny_matches)),
            "confirm_matches": list(set(confirm_matches)),
            "clearance_matches": list(set(clearance_matches)),
        }

    def _build_search_text(self, section_map: dict[str, str]) -> str:
        """Build prioritized search text."""
        parts = []
        for section in self.PRIORITY_SECTIONS:
            if section in section_map and section_map[section]:
                parts.append(section_map[section])
        if not parts:
            parts = list(section_map.values())
        return "\n\n".join(parts)


def _context(text: str, match: re.Match, window: int = 80) -> str:
    start = max(0, match.start() - window)
    end = min(len(text), match.end() + window)
    return text[start:end].strip()


def _find_section(ctx: str, section_map: dict[str, str]) -> str:
    """Find which section a context string belongs to."""
    for section, text in section_map.items():
        if section == "full":
            continue
        if ctx in text:
            return section
    return "misc"
