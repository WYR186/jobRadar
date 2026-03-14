"""
Deterministic extractor modules for Phase 3 JD Intelligence.

Each extractor is a pure function (or small class) that:
  - Takes section_map (dict[str, str]) as input
  - Returns a list of EvidenceSpan and extracted data
  - Does NOT call LLMs
  - Is designed to be combined with LLM extractors in Phase 4
"""
from core.services.extractors.sponsor import SponsorExtractor
from core.services.extractors.skills import SkillsExtractor
from core.services.extractors.experience import ExperienceExtractor
from core.services.extractors.remote import RemoteExtractor

__all__ = ["SponsorExtractor", "SkillsExtractor", "ExperienceExtractor", "RemoteExtractor"]
