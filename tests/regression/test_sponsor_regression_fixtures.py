"""Regression checks for sponsor/work-authorization JD fixture assets."""
from __future__ import annotations

import json

from pathlib import Path

from core.rules import compile_registry_patterns, load_sponsor_rules_registry
from core.schemas.job import SponsorshipStatus

REPO_ROOT = Path(__file__).resolve().parents[2]
SPONSOR_FIXTURE_PATH = REPO_ROOT / "fixtures" / "sponsor_cases" / "jd_regression_cases.json"

REQUIRED_FIELDS = {
    "fixture_id",
    "title",
    "category",
    "raw_text",
    "expected_sponsor_status",
    "expected_signal_types",
    "expected_risk_flags",
    "notes",
}

REQUIRED_CATEGORIES = {
    "explicit_no_sponsorship",
    "sponsor_unclear",
    "citizens_or_permanent_only",
    "clearance_defense_export_control",
    "international_friendly_ambiguous_positive",
    "no_sponsor_mention_high_quality_role",
    "low_quality_recruiter_style_jd",
    "intern_like_with_unrealistic_requirements",
    "high_quality_swe_ml_intern",
}

CATEGORY_TO_REQUIRED_TIERS = {
    "explicit_no_sponsorship": {"strong_negative_signals", "strong_citizenship_signals"},
    "sponsor_unclear": {"weak_authorization_signals", "ambiguous_signals"},
    "citizens_or_permanent_only": {"strong_citizenship_signals"},
    "clearance_defense_export_control": {"strong_clearance_signals"},
    "international_friendly_ambiguous_positive": {"ambiguous_signals"},
    "low_quality_recruiter_style_jd": {"weak_authorization_signals", "ambiguous_signals"},
    "intern_like_with_unrealistic_requirements": {"strong_citizenship_signals", "strong_negative_signals"},
}


def _load_fixture_cases() -> list[dict]:
    data = json.loads(SPONSOR_FIXTURE_PATH.read_text(encoding="utf-8"))
    return data["cases"]


def _rule_types() -> set[str]:
    registry = load_sponsor_rules_registry()
    return {
        rule.type
        for tier_rules in registry.categories.values()
        for rule in tier_rules
    }


def _matching_tiers(raw_text: str) -> set[str]:
    registry = load_sponsor_rules_registry()
    compiled = compile_registry_patterns(registry)

    matches: set[str] = set()
    for tier, rules in compiled.items():
        if any(pattern.search(raw_text) for pattern, _rule in rules):
            matches.add(tier)
    return matches


def test_fixture_schema_shape_and_status_enum() -> None:
    allowed_status = {status.value for status in SponsorshipStatus}

    for case in _load_fixture_cases():
        assert REQUIRED_FIELDS.issubset(case.keys()), case["fixture_id"]
        assert case["raw_text"].strip(), case["fixture_id"]
        assert case["expected_sponsor_status"] in allowed_status, case["fixture_id"]
        assert isinstance(case["expected_signal_types"], list), case["fixture_id"]
        assert isinstance(case["expected_risk_flags"], list), case["fixture_id"]


def test_fixture_coverage_includes_all_required_categories() -> None:
    categories = {case["category"] for case in _load_fixture_cases()}
    assert REQUIRED_CATEGORIES.issubset(categories)


def test_expected_signal_types_align_with_registry_types() -> None:
    known_types = _rule_types()

    for case in _load_fixture_cases():
        unknown_types = [
            signal_type
            for signal_type in case["expected_signal_types"]
            if signal_type not in known_types
        ]
        assert not unknown_types, (case["fixture_id"], unknown_types)


def test_high_signal_categories_have_regex_matches() -> None:
    for case in _load_fixture_cases():
        required_tiers = CATEGORY_TO_REQUIRED_TIERS.get(case["category"])
        if not required_tiers:
            continue

        matched_tiers = _matching_tiers(case["raw_text"])
        assert matched_tiers.intersection(required_tiers), (
            case["fixture_id"],
            matched_tiers,
        )
