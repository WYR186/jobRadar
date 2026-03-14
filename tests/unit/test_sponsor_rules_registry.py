"""Unit checks for sponsor/work-authorization rules registry integrity."""
from __future__ import annotations

import re

from core.rules import compile_registry_patterns, iter_rules, load_sponsor_rules_registry


REQUIRED_TIERS = {
    "strong_negative_signals",
    "strong_citizenship_signals",
    "strong_clearance_signals",
    "weak_authorization_signals",
    "ambiguous_signals",
}



def test_registry_has_required_tiers() -> None:
    registry = load_sponsor_rules_registry()
    assert REQUIRED_TIERS.issubset(set(registry.categories.keys()))



def test_each_rule_has_complete_fields() -> None:
    registry = load_sponsor_rules_registry()
    for tier, rule in iter_rules(registry):
        assert tier
        assert rule.pattern
        assert rule.type
        assert rule.strength
        assert rule.notes
        assert rule.example



def test_patterns_compile_without_errors() -> None:
    registry = load_sponsor_rules_registry()
    compiled = compile_registry_patterns(registry)

    for tier, rules in compiled.items():
        for pattern, _rule in rules:
            assert isinstance(pattern, re.Pattern), tier
