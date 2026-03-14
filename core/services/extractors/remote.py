"""Remote / hybrid / onsite work arrangement extractor."""
from __future__ import annotations

import re
from core.services.extractors.base import BaseExtractor
from core.schemas.extraction import EvidenceSpan


_REMOTE_PATTERNS = [
    (re.compile(r"\b(?:fully\s+)?remote\b(?!\s+(?:sensing|desktop|access|control))", re.IGNORECASE), "remote", 0.90),
    (re.compile(r"\bwork\s+from\s+(?:home|anywhere)\b", re.IGNORECASE), "remote", 0.90),
    (re.compile(r"\bwfh\b", re.IGNORECASE), "remote", 0.88),
    (re.compile(r"\bdistributed\s+team\b", re.IGNORECASE), "remote", 0.75),
]

_HYBRID_PATTERNS = [
    (re.compile(r"\bhybrid\b", re.IGNORECASE), "hybrid", 0.85),
    (re.compile(r"\b\d+\s*days?\s+(?:in\s+)?(?:office|onsite)\b", re.IGNORECASE), "hybrid", 0.82),
    (re.compile(r"\bflexible\s+work\b", re.IGNORECASE), "hybrid", 0.65),
]

_ONSITE_PATTERNS = [
    (re.compile(r"\bon-?site\b", re.IGNORECASE), "onsite", 0.85),
    (re.compile(r"\bin-?office\b", re.IGNORECASE), "onsite", 0.85),
    (re.compile(r"\bin\s+person\b", re.IGNORECASE), "onsite", 0.80),
    (re.compile(r"\bpresence\s+(?:in|at)\s+(?:our\s+)?office", re.IGNORECASE), "onsite", 0.80),
]

_ALL_PATTERNS = _REMOTE_PATTERNS + _HYBRID_PATTERNS + _ONSITE_PATTERNS


class RemoteExtractor(BaseExtractor):
    def extract(self, section_map: dict[str, str]) -> tuple[list[EvidenceSpan], dict]:
        evidence: list[EvidenceSpan] = []
        type_votes: dict[str, float] = {"remote": 0.0, "hybrid": 0.0, "onsite": 0.0}

        full = section_map.get("full", "")
        if not full:
            return evidence, {"remote_type": "unknown"}

        for pattern, remote_type, conf in _ALL_PATTERNS:
            for m in pattern.finditer(full):
                ctx = _ctx(full, m)
                evidence.append(EvidenceSpan(
                    text=ctx, section="full",
                    signal_type=f"remote_{remote_type}",
                    confidence=conf,
                ))
                type_votes[remote_type] = max(type_votes[remote_type], conf)

        # Determine final type
        if max(type_votes.values()) == 0:
            remote_type = "unknown"
        else:
            remote_type = max(type_votes, key=lambda k: type_votes[k])

        return evidence, {"remote_type": remote_type}


def _ctx(text: str, match: re.Match, window: int = 60) -> str:
    s = max(0, match.start() - 40)
    e = min(len(text), match.end() + 40)
    return text[s:e].strip()
