"""Unit tests for notification/feedback QA validation helpers."""
from __future__ import annotations

from core.utils.validators.notification_feedback_validators import (
    normalize_feedback_action,
    validate_dedup_metadata,
    validate_digest_payload,
    validate_feedback_event_qa_payload,
    validate_notification_decision_snapshot,
    validate_notification_history_entry,
    validate_notification_mode,
    validate_preferences_snapshot,
)


def test_normalize_feedback_action_aliases() -> None:
    assert normalize_feedback_action("OA_received") == "oa_received"
    assert normalize_feedback_action("oa-received") == "oa_received"
    assert normalize_feedback_action("bookmark") == "bookmarked"


def test_validate_notification_mode() -> None:
    errors, mode = validate_notification_mode("realtime")
    assert not errors
    assert mode == "realtime"

    bad_errors, bad_mode = validate_notification_mode("instant")
    assert bad_errors
    assert bad_mode is None


def test_validate_notification_decision_snapshot_and_preferences() -> None:
    valid_snapshot = {
        "job_id": "job-1",
        "class_label": "qualified",
        "total_score": 0.82,
        "sponsorship_status": "confirmed",
        "red_flags": [],
        "top_reasons": ["Strong fit"],
    }
    valid_preferences = {
        "notify_above_score": 0.65,
        "realtime_labels": ["qualified"],
        "digest_enabled": True,
    }
    invalid_snapshot = {
        "job_id": "",
        "class_label": "promising",
        "total_score": 1.3,
        "sponsorship_status": "maybe",
        "red_flags": [""],
        "top_reasons": [""],
    }

    assert not validate_notification_decision_snapshot(valid_snapshot)
    assert not validate_preferences_snapshot(valid_preferences)

    errors = validate_notification_decision_snapshot(invalid_snapshot)
    assert errors
    assert any("job_id" in error for error in errors)


def test_validate_digest_payload_structure() -> None:
    valid_payload = {
        "schema_version": "1.0",
        "digest_date": "2026-03-13",
        "channel": "console",
        "items": [
            {
                "job_id": "job-1",
                "title": "ML Intern",
                "company": "Acme",
                "class_label": "qualified",
                "total_score": 0.85,
                "sponsorship_status": "confirmed",
                "recommended_resume": "resume-ml",
                "key_reasons": ["fit"],
            }
        ],
    }
    invalid_payload = {
        "schema_version": "1.0",
        "digest_date": "03-13-2026",
        "channel": "pager",
        "items": [
            {
                "job_id": "job-1",
                "title": "Job",
                "company": "Acme",
                "class_label": "stretch",
                "total_score": 0.4,
                "sponsorship_status": "unknown",
                "key_reasons": ["ok"],
            },
            {
                "job_id": "job-1",
                "title": "Dup",
                "company": "Acme",
                "class_label": "qualified",
                "total_score": 0.7,
                "sponsorship_status": "unknown",
                "key_reasons": [],
            },
        ],
    }

    assert validate_digest_payload(valid_payload).is_valid

    invalid_result = validate_digest_payload(invalid_payload)
    assert not invalid_result.is_valid
    assert any("digest_date" in error for error in invalid_result.errors)


def test_validate_feedback_event_qa_payload() -> None:
    valid_payload = {
        "schema_version": "1.0",
        "event_id": "evt-1",
        "job_id": "job-1",
        "user_id": "default",
        "action": "OA_received",
        "created_at": "2026-03-13T10:00:00Z",
        "metadata": {"source": "ui"},
    }
    invalid_payload = {
        "schema_version": "1.0",
        "event_id": "",
        "job_id": "",
        "user_id": "default",
        "action": "hired",
        "created_at": "bad-ts",
        "metadata": "bad",
    }

    assert validate_feedback_event_qa_payload(valid_payload).is_valid

    invalid_result = validate_feedback_event_qa_payload(invalid_payload)
    assert not invalid_result.is_valid
    assert any("action" in error for error in invalid_result.errors)


def test_validate_notification_history_entry_and_dedup_metadata() -> None:
    valid_history = {
        "schema_version": "1.0",
        "history_id": "hist-1",
        "job_id": "job-1",
        "mode": "realtime",
        "channel": "email",
        "status": "sent",
        "dedup_key": "job-1|realtime|email",
        "created_at": "2026-03-13T09:00:00Z",
        "sent_at": "2026-03-13T09:00:01Z",
    }
    invalid_history = {
        "schema_version": "1.0",
        "history_id": "",
        "job_id": "job-1",
        "mode": "instant",
        "channel": "sms",
        "status": "done",
        "dedup_key": "",
        "created_at": "bad",
    }

    assert validate_notification_history_entry(valid_history).is_valid
    bad_history = validate_notification_history_entry(invalid_history)
    assert not bad_history.is_valid

    valid_dedup = {
        "job_id": "job-1",
        "canonical_identity": "acme|intern|remote",
        "dedup_key": "acme_intern_remote",
        "mode": "digest",
        "previous_notifications": [
            {
                "mode": "digest",
                "sent_at": "2026-03-13T08:00:00Z",
                "score": 0.6,
            }
        ],
        "cooldown_seconds": 3600,
        "elapsed_seconds": 1800,
    }
    invalid_dedup = {
        "job_id": "",
        "canonical_identity": "",
        "dedup_key": "",
        "mode": "instant",
        "previous_notifications": [{"mode": "realtime", "sent_at": "bad", "score": 1.5}],
        "cooldown_seconds": -1,
        "elapsed_seconds": -2,
        "should_send_override": True,
    }

    assert validate_dedup_metadata(valid_dedup).is_valid
    bad_dedup = validate_dedup_metadata(invalid_dedup)
    assert not bad_dedup.is_valid
