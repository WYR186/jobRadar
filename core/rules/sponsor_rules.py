"""Sponsor and work-authorization rule registry helpers.

This module intentionally stays lightweight and side-effect free so the main
engine can import these assets without coupling.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class SponsorRule:
    pattern: str
    type: str
    strength: str
    notes: str
    example: str


@dataclass(frozen=True)
class SponsorRulesRegistry:
    registry_version: str
    schema_version: str
    last_updated: str
    notes: str
    categories: dict[str, tuple[SponsorRule, ...]]


def _default_registry_path() -> Path:
    return Path(__file__).with_name("sponsor_rules_registry.json")


def load_sponsor_rules_registry(path: str | Path | None = None) -> SponsorRulesRegistry:
    """Load the sponsor rules registry from JSON."""
    registry_path = Path(path) if path else _default_registry_path()
    raw = json.loads(registry_path.read_text(encoding="utf-8"))

    categories: dict[str, tuple[SponsorRule, ...]] = {}
    for tier, rules in raw.get("categories", {}).items():
        categories[tier] = tuple(SponsorRule(**rule) for rule in rules)

    return SponsorRulesRegistry(
        registry_version=raw["registry_version"],
        schema_version=raw["schema_version"],
        last_updated=raw["last_updated"],
        notes=raw["notes"],
        categories=categories,
    )


def iter_rules(registry: SponsorRulesRegistry) -> Iterable[tuple[str, SponsorRule]]:
    """Yield (tier, rule) pairs for all rules in declaration order."""
    for tier, rules in registry.categories.items():
        for rule in rules:
            yield tier, rule


def compile_registry_patterns(
    registry: SponsorRulesRegistry,
    *,
    flags: int = re.IGNORECASE,
) -> dict[str, tuple[tuple[re.Pattern[str], SponsorRule], ...]]:
    """Compile regex patterns by tier for quick matching in tests or engines."""
    compiled: dict[str, tuple[tuple[re.Pattern[str], SponsorRule], ...]] = {}
    for tier, rules in registry.categories.items():
        compiled[tier] = tuple((re.compile(rule.pattern, flags), rule) for rule in rules)
    return compiled
