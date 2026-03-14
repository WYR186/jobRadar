"""Regression checks for notification dedup boundary fixtures."""
from __future__ import annotations

import json
from pathlib import Path

from core.utils.validators.notification_feedback_validators import validate_dedup_metadata

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_PATH = REPO_ROOT / "fixtures" / "notification_cases" / "dedup_boundary_cases.json"

REQUIRED_FIELDS = {
    "fixture_id",
    "category",
    "dedup_snapshot",
    "expected_should_send",
    "expected_reason",
    "notes",
}

REQUIRED_CATEGORIES = {
    "same_job_same_mode_repeated",
    "same_job_realtime_then_digest",
    "same_job_reextract_rescore",
    "content_changed_identity_same",
    "cooldown_window_active",
}


def _load_cases() -> list[dict]:
    data = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    return data["cases"]


def test_dedup_fixture_shape_and_contract_sanity() -> None:
    for case in _load_cases():
        assert REQUIRED_FIELDS.issubset(case), case.get("fixture_id")
        assert isinstance(case["expected_should_send"], bool), case["fixture_id"]
        assert isinstance(case["expected_reason"], str) and case["expected_reason"].strip(), case["fixture_id"]

        result = validate_dedup_metadata(case["dedup_snapshot"])
        assert result.is_valid, (case["fixture_id"], result.errors)


def test_dedup_category_coverage() -> None:
    categories = {case["category"] for case in _load_cases()}
    assert REQUIRED_CATEGORIES.issubset(categories)


def test_cooldown_boundary_expectations() -> None:
    by_category = {case["category"]: case for case in _load_cases()}

    active = by_category["cooldown_window_active"]
    assert active["expected_should_send"] is False

    expired = by_category.get("cooldown_window_expired")
    assert expired is not None
    assert expired["expected_should_send"] is True
