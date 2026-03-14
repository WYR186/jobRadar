"""Base extractor interface."""
from __future__ import annotations
from abc import ABC, abstractmethod
from core.schemas.extraction import EvidenceSpan


class BaseExtractor(ABC):
    """
    Abstract base for all deterministic extractors.

    Contract:
    - Input: section_map (dict[str, str]) — output of JD section splitter
    - Output: list[EvidenceSpan] + extractor-specific data dict
    """

    @abstractmethod
    def extract(self, section_map: dict[str, str]) -> tuple[list[EvidenceSpan], dict]:
        """
        Run extraction on section_map.

        Returns:
            (evidence_spans, data_dict)
            data_dict keys are extractor-specific.
        """
        ...

    def _search_sections(
        self,
        pattern,
        section_map: dict[str, str],
        priority_sections: list[str] | None = None,
        signal_type: str = "generic",
        confidence: float = 0.8,
    ) -> list[EvidenceSpan]:
        """
        Search for a regex pattern across sections.
        Prioritize specific sections if specified.
        """
        import re
        spans: list[EvidenceSpan] = []
        sections_to_search = (
            priority_sections
            if priority_sections
            else list(section_map.keys())
        )
        # Also search misc and full if not already included
        all_sections = list(dict.fromkeys(sections_to_search + ["misc", "full"]))
        seen_texts: set[str] = set()

        for section in all_sections:
            text = section_map.get(section, "")
            if not text:
                continue
            for match in pattern.finditer(text):
                matched_text = match.group(0).strip()
                # Get surrounding context (up to 100 chars)
                start = max(0, match.start() - 40)
                end = min(len(text), match.end() + 60)
                context = text[start:end].strip()
                if context not in seen_texts:
                    seen_texts.add(context)
                    spans.append(EvidenceSpan(
                        text=context,
                        section=section,
                        signal_type=signal_type,
                        confidence=confidence,
                        start_char=match.start(),
                        end_char=match.end(),
                    ))
        return spans
