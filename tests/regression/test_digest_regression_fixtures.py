"""Regression checks for digest fixture assets."""
from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_PATH = REPO_ROOT / "fixtures" / "notification_cases" / "digest_regression_cases.json"

REQUIRED_FIELDS = {
    "fixture_id",
    "category",
    "digest_input",
    "expected_item_order",
    "expected_item_count",
    "expected_contains_sponsor_risk",
    "expected_contains_best_resume",
    "expected_contains_top_reasons",
    "notes",
}

REQUIRED_CATEGORIES = {
    "qualified_stretch_mixed_sort",
    "digest_truncation_logic",
    "sponsor_risk_display",
    "duplicate_item_suppression",
    "empty_digest_case",
}


def _load_cases() -> list[dict]:
    data = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    return data["cases"]


def test_digest_fixture_shape_and_counts() -> None:
    for case in _load_cases():
        assert REQUIRED_FIELDS.issubset(case), case.get("fixture_id")

        digest_input = case["digest_input"]
        assert isinstance(digest_input, dict), case["fixture_id"]
        assert isinstance(digest_input.get("digest_date"), str) and digest_input["digest_date"], case["fixture_id"]
        assert isinstance(digest_input.get("channel"), str) and digest_input["channel"], case["fixture_id"]

        items = digest_input.get("items")
        assert isinstance(items, list), case["fixture_id"]

        expected_order = case["expected_item_order"]
        assert isinstance(expected_order, list), case["fixture_id"]
        assert case["expected_item_count"] == len(expected_order), case["fixture_id"]

        for key in (
            "expected_contains_sponsor_risk",
            "expected_contains_best_resume",
            "expected_contains_top_reasons",
        ):
            assert isinstance(case[key], bool), (case["fixture_id"], key)


def test_digest_category_coverage() -> None:
    categories = {case["category"] for case in _load_cases()}
    assert REQUIRED_CATEGORIES.issubset(categories)


def test_digest_specific_regression_expectations() -> None:
    by_category = {case["category"]: case for case in _load_cases()}

    truncation_case = by_category["digest_truncation_logic"]
    max_items = truncation_case["digest_input"]["max_items"]
    assert truncation_case["expected_item_count"] <= max_items

    duplicate_case = by_category["duplicate_item_suppression"]
    assert len(duplicate_case["digest_input"]["items"]) > duplicate_case["expected_item_count"]

    empty_case = by_category["empty_digest_case"]
    assert empty_case["expected_item_count"] == 0
    assert empty_case["expected_item_order"] == []
