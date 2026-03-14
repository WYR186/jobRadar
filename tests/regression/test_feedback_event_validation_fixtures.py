"""Regression checks for feedback event validation fixtures."""
from __future__ import annotations

import json
from pathlib import Path

from core.utils.validators.contract_validators import validate_feedback_event
from core.utils.validators.notification_feedback_validators import validate_feedback_event_qa_payload

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_PATH = REPO_ROOT / "fixtures" / "notification_cases" / "feedback_event_validation_cases.json"

REQUIRED_FIELDS = {
    "fixture_id",
    "event_type",
    "payload",
    "expected_shared_contract_valid",
    "expected_qa_contract_valid",
    "expected_job_association_valid",
    "expected_duplicate_policy",
    "notes",
}

REQUIRED_EVENT_TYPES = {
    "applied",
    "skipped",
    "bookmarked",
    "OA_received",
    "interview",
    "rejected",
    "offer",
}


def _load_cases() -> list[dict]:
    data = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    return data["cases"]


def test_feedback_fixture_shape_and_expected_flags() -> None:
    for case in _load_cases():
        assert REQUIRED_FIELDS.issubset(case), case.get("fixture_id")

        for key in (
            "expected_shared_contract_valid",
            "expected_qa_contract_valid",
            "expected_job_association_valid",
        ):
            assert isinstance(case[key], bool), (case["fixture_id"], key)

        assert isinstance(case["expected_duplicate_policy"], str) and case["expected_duplicate_policy"].strip(), case["fixture_id"]
        assert isinstance(case["payload"], dict), case["fixture_id"]


def test_feedback_required_event_type_coverage() -> None:
    event_types = {case["event_type"] for case in _load_cases()}
    assert REQUIRED_EVENT_TYPES.issubset(event_types)


def test_feedback_fixture_contract_expectations() -> None:
    for case in _load_cases():
        payload = case["payload"]
        shared_result = validate_feedback_event(payload)
        qa_result = validate_feedback_event_qa_payload(payload)

        assert shared_result.is_valid is case["expected_shared_contract_valid"], (
            case["fixture_id"],
            shared_result.errors,
        )
        assert qa_result.is_valid is case["expected_qa_contract_valid"], (
            case["fixture_id"],
            qa_result.errors,
        )

        association_ok = isinstance(payload.get("job_id"), str) and bool(payload.get("job_id", "").strip())
        assert association_ok is case["expected_job_association_valid"], case["fixture_id"]
