"""Experience and education requirement extractor."""
from __future__ import annotations

import re
from core.services.extractors.base import BaseExtractor
from core.schemas.extraction import EvidenceSpan


_YEARS_PATTERN = re.compile(
    r"(\d+)\+?\s*(?:-\s*\d+\s*)?years?\s+(?:of\s+)?(?:(?:relevant|professional|hands-?on|industry|work)\s+)?experience",
    re.IGNORECASE,
)

_EDUCATION_PATTERNS = [
    (re.compile(r"\b(phd|doctorate|ph\.d)\b", re.IGNORECASE), "phd"),
    (re.compile(r"\b(master.?s?|m\.?s\.?|meng|m\.?eng)\b", re.IGNORECASE), "ms"),
    (re.compile(r"\b(bachelor.?s?|b\.?s\.?|beng|b\.?eng|b\.?a\.?)\b", re.IGNORECASE), "bs"),
    (re.compile(r"\bassociate.?s?\s+degree\b", re.IGNORECASE), "associates"),
]

_FIELD_PATTERNS = re.compile(
    r"\b(computer\s+science|cs|electrical\s+engineering|ece|software\s+engineering|"
    r"data\s+science|mathematics|statistics|physics|machine\s+learning)\b",
    re.IGNORECASE,
)

_EDUCATION_LEVEL_HIERARCHY = {"phd": 4, "ms": 3, "bs": 2, "associates": 1}


class ExperienceExtractor(BaseExtractor):
    def extract(self, section_map: dict[str, str]) -> tuple[list[EvidenceSpan], dict]:
        evidence: list[EvidenceSpan] = []
        years_found: list[int] = []
        education_levels: list[str] = []
        education_fields: set[str] = set()

        search_sections = ["requirements", "preferred", "misc", "full"]

        for section in search_sections:
            text = section_map.get(section, "")
            if not text:
                continue

            # Years of experience
            for m in _YEARS_PATTERN.finditer(text):
                years = int(m.group(1))
                if 0 < years <= 20:  # sanity check
                    years_found.append(years)
                    ctx = _ctx(text, m)
                    evidence.append(EvidenceSpan(
                        text=ctx, section=section,
                        signal_type="experience_years", confidence=0.85,
                    ))

            # Education level
            for pattern, level in _EDUCATION_PATTERNS:
                for m in pattern.finditer(text):
                    education_levels.append(level)
                    ctx = _ctx(text, m)
                    evidence.append(EvidenceSpan(
                        text=ctx, section=section,
                        signal_type="education_level", confidence=0.85,
                    ))

            # Education fields
            for m in _FIELD_PATTERNS.finditer(text):
                field = m.group(0).strip().lower()
                education_fields.add(field)

        min_years = min(years_found) if years_found else None

        # Pick highest-mentioned education level (most restrictive requirement)
        education_level = None
        if education_levels:
            education_level = max(
                set(education_levels),
                key=lambda lvl: _EDUCATION_LEVEL_HIERARCHY.get(lvl, 0)
            )

        return evidence, {
            "min_years": min_years,
            "education_level": education_level,
            "education_fields": sorted(education_fields),
        }


def _ctx(text: str, match: re.Match, window: int = 80) -> str:
    s = max(0, match.start() - 40)
    e = min(len(text), match.end() + 40)
    return text[s:e].strip()
