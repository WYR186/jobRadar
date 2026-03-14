"""Contract tests for notification, digest, feedback, and dedup QA payloads."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from core.utils.validators.contract_validators import (
    validate_feedback_event,
    validate_notification_payload,
)
from core.utils.validators.notification_feedback_validators import (
    validate_dedup_metadata,
    validate_digest_payload,
    validate_feedback_event_qa_payload,
    validate_notification_history_entry,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
NOTIFICATION_PAYLOAD_CASES = REPO_ROOT / "fixtures" / "notification_cases" / "notification_payload_contract_cases.json"
DIGEST_PAYLOAD_CASES = REPO_ROOT / "fixtures" / "notification_cases" / "digest_payload_contract_cases.json"
NOTIFICATION_HISTORY_CASES = REPO_ROOT / "fixtures" / "notification_cases" / "notification_history_contract_cases.json"
DEDUP_METADATA_CASES = REPO_ROOT / "fixtures" / "notification_cases" / "dedup_metadata_contract_cases.json"
FEEDBACK_VALIDATION_CASES = REPO_ROOT / "fixtures" / "notification_cases" / "feedback_event_validation_cases.json"


def _load_cases(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["cases"]


def test_notification_payload_contract_cases() -> None:
    for case in _load_cases(NOTIFICATION_PAYLOAD_CASES):
        result = validate_notification_payload(case["payload"])
        assert result.is_valid is case["expected_valid"], (
            case["fixture_id"],
            result.errors,
        )


def test_digest_payload_contract_cases() -> None:
    for case in _load_cases(DIGEST_PAYLOAD_CASES):
        result = validate_digest_payload(case["payload"])
        assert result.is_valid is case["expected_valid"], (
            case["fixture_id"],
            result.errors,
        )


def test_notification_history_contract_cases() -> None:
    for case in _load_cases(NOTIFICATION_HISTORY_CASES):
        result = validate_notification_history_entry(case["payload"])
        assert result.is_valid is case["expected_valid"], (
            case["fixture_id"],
            result.errors,
        )


def test_dedup_metadata_contract_cases() -> None:
    for case in _load_cases(DEDUP_METADATA_CASES):
        result = validate_dedup_metadata(case["payload"])
        assert result.is_valid is case["expected_valid"], (
            case["fixture_id"],
            result.errors,
        )


def test_feedback_event_validation_contract_cases() -> None:
    for case in _load_cases(FEEDBACK_VALIDATION_CASES):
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

        expected_assoc = case["expected_job_association_valid"]
        actual_assoc = isinstance(payload.get("job_id"), str) and bool(payload["job_id"].strip())
        assert actual_assoc is expected_assoc, case["fixture_id"]


@pytest.mark.skip(
    reason=(
        "waiting on shared contract freeze: digest payload schema is QA-layer only "
        "and not yet defined under core/schemas"
    )
)
def test_placeholder_shared_digest_schema_contract() -> None:
    """Current assumption: digest payload is validated in QA helper until shared contract freezes."""


@pytest.mark.skip(
    reason=(
        "waiting on shared contract freeze: extended feedback actions "
        "(bookmarked/oa_received/interview/rejected/offer) are not in shared FeedbackEvent enum"
    )
)
def test_placeholder_extended_feedback_actions_in_shared_schema() -> None:
    """Current assumption: extended feedback actions remain QA-layer validations."""
