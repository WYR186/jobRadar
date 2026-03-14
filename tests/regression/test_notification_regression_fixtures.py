"""Regression checks for notification routing fixture assets."""
from __future__ import annotations

import json
from pathlib import Path

from core.utils.validators.notification_feedback_validators import (
    validate_notification_decision_snapshot,
    validate_notification_mode,
    validate_preferences_snapshot,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_PATH = REPO_ROOT / "fixtures" / "notification_cases" / "notification_regression_cases.json"

REQUIRED_FIELDS = {
    "fixture_id",
    "category",
    "decision_snapshot",
    "preferences_snapshot",
    "expected_notification_mode",
    "expected_should_send",
    "expected_reason",
    "notes",
}

REQUIRED_CATEGORIES = {
    "qualified_realtime",
    "stretch_digest",
    "low_chance_suppressed",
    "sponsor_unclear_boundary",
    "high_score_high_risk_boundary",
    "rescore_duplicate_suppression",
    "job_status_change_route_shift",
    "missing_required_fields_safe_fail",
}


def _load_cases() -> list[dict]:
    data = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    return data["cases"]


def test_notification_fixture_shape_and_mode_sanity() -> None:
    for case in _load_cases():
        assert REQUIRED_FIELDS.issubset(case), case.get("fixture_id")

        mode_errors, _mode = validate_notification_mode(case["expected_notification_mode"])
        assert not mode_errors, (case["fixture_id"], mode_errors)

        assert isinstance(case["expected_should_send"], bool), case["fixture_id"]
        assert isinstance(case["expected_reason"], str) and case["expected_reason"].strip(), case["fixture_id"]

        decision_errors = validate_notification_decision_snapshot(case["decision_snapshot"])
        preference_errors = validate_preferences_snapshot(case["preferences_snapshot"])

        if case["category"] == "missing_required_fields_safe_fail":
            assert decision_errors, case["fixture_id"]
        else:
            assert not decision_errors, (case["fixture_id"], decision_errors)
            assert not preference_errors, (case["fixture_id"], preference_errors)


def test_notification_category_coverage() -> None:
    categories = {case["category"] for case in _load_cases()}
    assert REQUIRED_CATEGORIES.issubset(categories)


def test_notification_expectation_consistency() -> None:
    by_category = {case["category"]: case for case in _load_cases()}

    assert by_category["qualified_realtime"]["expected_should_send"] is True
    assert by_category["qualified_realtime"]["expected_notification_mode"] == "realtime"

    assert by_category["stretch_digest"]["expected_notification_mode"] == "digest"
    assert by_category["low_chance_suppressed"]["expected_should_send"] is False

    assert by_category["rescore_duplicate_suppression"]["expected_should_send"] is False
    assert by_category["missing_required_fields_safe_fail"]["expected_notification_mode"] == "skip"
