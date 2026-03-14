"""Benchmark regression checks for sponsor/work-authorization fixture quality."""
from __future__ import annotations

import json
from pathlib import Path

from core.rules import compile_registry_patterns, load_sponsor_rules_registry
from core.schemas.job import SponsorshipStatus

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_PATH = REPO_ROOT / "fixtures" / "sponsor_cases" / "sponsor_benchmark_cases.json"

REQUIRED_FIELDS = {
    "fixture_id",
    "category",
    "raw_text",
    "expected_sponsor_status",
    "expected_signal_types",
    "expected_confidence_band",
    "expected_red_flags",
    "notes",
}

REQUIRED_CATEGORIES = {
    "explicit_no_sponsorship",
    "future_sponsorship_not_supported",
    "citizens_or_green_card_restriction",
    "security_clearance_export_control",
    "sponsor_unclear_with_authorization_language",
    "international_student_friendly_or_neutral",
    "no_sponsor_mention_high_quality_intern",
    "confusing_legal_language_false_positive_risk",
    "mixed_signal_ambiguous_outcome",
}

CONFIDENCE_BANDS = {"low", "medium", "high"}

CATEGORY_TO_REQUIRED_TIERS = {
    "explicit_no_sponsorship": {"strong_negative_signals"},
    "future_sponsorship_not_supported": {"strong_negative_signals"},
    "citizens_or_green_card_restriction": {"strong_citizenship_signals"},
    "security_clearance_export_control": {"strong_clearance_signals"},
    "sponsor_unclear_with_authorization_language": {"weak_authorization_signals"},
    "international_student_friendly_or_neutral": {"ambiguous_signals"},
    "confusing_legal_language_false_positive_risk": {"weak_authorization_signals"},
    "mixed_signal_ambiguous_outcome": {
        "weak_authorization_signals",
        "strong_clearance_signals",
        "ambiguous_signals",
    },
}


def _load_cases() -> list[dict]:
    data = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    return data["cases"]


def _known_signal_types() -> set[str]:
    registry = load_sponsor_rules_registry()
    return {
        rule.type
        for tier_rules in registry.categories.values()
        for rule in tier_rules
    }


def _matching_tiers(raw_text: str) -> set[str]:
    registry = load_sponsor_rules_registry()
    compiled = compile_registry_patterns(registry)

    matched: set[str] = set()
    for tier, rules in compiled.items():
        if any(pattern.search(raw_text) for pattern, _rule in rules):
            matched.add(tier)
    return matched


def test_benchmark_fixture_schema_and_enum_sanity() -> None:
    allowed_statuses = {status.value for status in SponsorshipStatus}

    for case in _load_cases():
        assert REQUIRED_FIELDS.issubset(case), case.get("fixture_id")
        assert case["expected_sponsor_status"] in allowed_statuses, case["fixture_id"]
        assert case["expected_confidence_band"] in CONFIDENCE_BANDS, case["fixture_id"]
        assert isinstance(case["expected_signal_types"], list), case["fixture_id"]
        assert isinstance(case["expected_red_flags"], list), case["fixture_id"]
        assert case["raw_text"].strip(), case["fixture_id"]


def test_benchmark_fixture_category_coverage() -> None:
    categories = {case["category"] for case in _load_cases()}
    assert REQUIRED_CATEGORIES.issubset(categories)


def test_expected_signal_types_are_registry_known() -> None:
    known_types = _known_signal_types()

    for case in _load_cases():
        unknown_types = [
            signal_type
            for signal_type in case["expected_signal_types"]
            if signal_type not in known_types
        ]
        assert not unknown_types, (case["fixture_id"], unknown_types)


def test_high_signal_benchmark_categories_hit_required_tiers() -> None:
    for case in _load_cases():
        required_tiers = CATEGORY_TO_REQUIRED_TIERS.get(case["category"])
        if not required_tiers:
            continue

        matched_tiers = _matching_tiers(case["raw_text"])
        assert matched_tiers.intersection(required_tiers), (case["fixture_id"], matched_tiers)


def test_false_positive_guard_case_remains_unknown() -> None:
    guard_cases = [
        case
        for case in _load_cases()
        if case["category"] == "confusing_legal_language_false_positive_risk"
    ]
    assert guard_cases
    assert all(case["expected_sponsor_status"] == "unknown" for case in guard_cases)
