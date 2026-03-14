"""Contract validator tests for frozen shared schema outputs."""
from __future__ import annotations

from core.utils.validators.contract_validators import (
    validate_canonical_job,
    validate_extraction_result,
    validate_feedback_event,
    validate_notification_payload,
    validate_resume_feature_set,
    validate_score_result,
    validate_user_preferences,
)


def test_validate_canonical_job_accepts_minimal_valid_payload() -> None:
    payload = {
        "source": "linkedin",
        "title": "Software Engineer Intern",
        "company": "Acme",
    }
    result = validate_canonical_job(payload)

    assert result.is_valid, result.errors
    assert result.normalized_payload is not None
    assert result.normalized_payload["schema_version"] == "1.0"


def test_validate_canonical_job_rejects_missing_required_field() -> None:
    payload = {
        "title": "Software Engineer Intern",
        "company": "Acme",
    }
    result = validate_canonical_job(payload)

    assert not result.is_valid
    assert any("source" in error for error in result.errors)


def test_validate_canonical_job_rejects_timestamp_and_content_hash_issues() -> None:
    payload = {
        "source": "linkedin",
        "title": "Software Engineer",
        "company": "Acme",
        "source_url": "ftp://jobs.example.com/1",
        "content_hash": "abc123",
        "created_at": "2026-03-13T10:00:00Z",
        "updated_at": "2026-03-13T09:59:59Z",
    }
    result = validate_canonical_job(payload)

    assert not result.is_valid
    assert any("source_url" in error for error in result.errors)
    assert any("content_hash" in error for error in result.errors)
    assert any("updated_at" in error for error in result.errors)


def test_validate_extraction_result_checks_method_and_version() -> None:
    valid_payload = {
        "job_id": "job-123",
        "sponsorship_status": "unknown",
        "sponsorship_confidence": 0.5,
        "extractor_version": "0.1",
        "extraction_method": "hybrid",
    }
    invalid_payload = {
        "job_id": "job-123",
        "sponsorship_status": "unknown",
        "sponsorship_confidence": 0.5,
        "extractor_version": "invalid",
        "extraction_method": "manual",
    }

    assert validate_extraction_result(valid_payload).is_valid

    invalid_result = validate_extraction_result(invalid_payload)
    assert not invalid_result.is_valid
    assert any("extractor_version" in error for error in invalid_result.errors)
    assert any("extraction_method" in error for error in invalid_result.errors)


def test_validate_resume_feature_set_checks_variant_enum() -> None:
    valid_payload = {
        "resume_id": "resume-1",
        "variant": "ml",
        "feature_version": "0.1",
    }
    invalid_payload = {
        "resume_id": "resume-1",
        "variant": "frontend",
        "feature_version": "0.1",
    }

    assert validate_resume_feature_set(valid_payload).is_valid
    invalid_result = validate_resume_feature_set(invalid_payload)

    assert not invalid_result.is_valid
    assert any("variant" in error for error in invalid_result.errors)


def test_validate_score_result_checks_priority_enum() -> None:
    valid_payload = {
        "job_id": "job-1",
        "total_score": 0.75,
        "scoring_version": "0.1",
        "breakdown": {
            "sponsorship_score": 0.8,
            "skill_match_score": 0.7,
            "domain_match_score": 0.7,
            "level_match_score": 0.7,
            "recency_score": 0.8,
        },
        "priority": "high",
    }
    invalid_payload = {
        "job_id": "job-1",
        "total_score": 0.75,
        "scoring_version": "0.1",
        "breakdown": {
            "sponsorship_score": 0.8,
            "skill_match_score": 0.7,
            "domain_match_score": 0.7,
            "level_match_score": 0.7,
            "recency_score": 0.8,
        },
        "priority": "urgent",
    }

    assert validate_score_result(valid_payload).is_valid
    invalid_result = validate_score_result(invalid_payload)

    assert not invalid_result.is_valid
    assert any("priority" in error for error in invalid_result.errors)


def test_validate_notification_payload_checks_channel_and_status() -> None:
    valid_payload = {
        "job_id": "job-1",
        "title": "SWE Intern",
        "company": "Acme",
        "sponsorship_status": "confirmed",
        "total_score": 0.9,
        "channel": "email",
    }
    invalid_payload = {
        "job_id": "job-1",
        "title": "SWE Intern",
        "company": "Acme",
        "sponsorship_status": "possible",
        "total_score": 0.9,
        "channel": "sms",
    }

    assert validate_notification_payload(valid_payload).is_valid
    invalid_result = validate_notification_payload(invalid_payload)

    assert not invalid_result.is_valid
    assert any("channel" in error for error in invalid_result.errors)
    assert any("sponsorship_status" in error for error in invalid_result.errors)


def test_validate_user_preferences_checks_enums_and_thresholds() -> None:
    valid_payload = {
        "user_id": "u-1",
        "visa_status": "F1-OPT",
        "target_job_types": ["intern", "new_grad"],
        "notification_channels": ["console", "email"],
        "min_score_threshold": 0.4,
        "notify_above_score": 0.6,
    }
    invalid_payload = {
        "user_id": "u-1",
        "visa_status": "F1",
        "target_job_types": ["intern", "contract"],
        "notification_channels": ["sms"],
        "min_score_threshold": 1.2,
        "notify_above_score": -0.1,
    }

    assert validate_user_preferences(valid_payload).is_valid
    invalid_result = validate_user_preferences(invalid_payload)

    assert not invalid_result.is_valid
    assert any("visa_status" in error for error in invalid_result.errors)
    assert any("target_job_types" in error for error in invalid_result.errors)
    assert any("notification_channels" in error for error in invalid_result.errors)
    assert any("min_score_threshold" in error for error in invalid_result.errors)
    assert any("notify_above_score" in error for error in invalid_result.errors)


def test_validate_feedback_event_checks_action_enum() -> None:
    valid_payload = {
        "job_id": "job-1",
        "action": "applied",
    }
    invalid_payload = {
        "job_id": "job-1",
        "action": "ignored",
    }

    assert validate_feedback_event(valid_payload).is_valid
    invalid_result = validate_feedback_event(invalid_payload)

    assert not invalid_result.is_valid
    assert any("action" in error for error in invalid_result.errors)
