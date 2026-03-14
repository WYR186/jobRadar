"""Rule assets for bounded detection and scoring support."""

from .sponsor_rules import (
    SponsorRule,
    SponsorRulesRegistry,
    compile_registry_patterns,
    iter_rules,
    load_sponsor_rules_registry,
)

__all__ = [
    "SponsorRule",
    "SponsorRulesRegistry",
    "compile_registry_patterns",
    "iter_rules",
    "load_sponsor_rules_registry",
]
