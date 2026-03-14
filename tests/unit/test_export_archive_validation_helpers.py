"""Unit tests for export/archive/readiness validation helpers."""
from __future__ import annotations

from core.utils.validators.export_archive_validators import (
    validate_config_boundary_payload,
    validate_export_archive_payload,
    validate_ownership_readiness_payload,
)


def test_validate_export_archive_payload_semantics_and_placeholder_honesty() -> None:
    valid_payload = {
        "schema_version": "1.0",
        "export_type": "placeholder_heavy_export",
        "export_id": "exp-ph-unit-001",
        "generated_at": "2026-03-13T18:40:00Z",
        "owner_scope": {
            "owner_id": "default",
            "scope_mode": "multi_user_readiness_placeholder",
            "readiness_status": "future_multi_user",
            "readiness_notes": "Placeholder ownership metadata for readiness only.",
        },
        "entity_links": {
            "owner_id": "default",
            "job_ids": ["job-1"],
            "resume_ids": [],
            "feedback_event_ids": [],
        },
        "records": [
            {
                "record_id": "row-1",
                "owner_id": "default",
                "job_id": "job-1",
                "classification": "Stretch",
                "total_score": 0.57,
                "sponsorship_status": "unknown",
                "decided_at": "2026-03-13T12:00:00Z",
            }
        ],
        "readiness_only_fields": ["owner_scope.org_id"],
        "placeholder_honesty_note": "Not a completed multi-user boundary.",
        "production_ready": False,
        "export_format": "json",
    }

    invalid_payload = {
        **valid_payload,
        "production_ready": True,
    }

    assert validate_export_archive_payload(valid_payload).is_valid

    invalid_result = validate_export_archive_payload(invalid_payload)
    assert not invalid_result.is_valid
    assert any("production_ready" in error for error in invalid_result.errors)


def test_validate_ownership_readiness_payload_scope_consistency() -> None:
    valid_payload = {
        "schema_version": "1.0",
        "owner_scope": {
            "owner_id": "default",
            "scope_mode": "single_user_placeholder",
            "readiness_status": "readiness_only",
            "readiness_notes": "Placeholder scope for future migration.",
        },
        "preferences_scope": {"owner_id": "default", "user_preferences_id": "prefs-default"},
        "resume_scope": {"owner_id": "default", "resume_ids": ["resume-swe"]},
        "feedback_scope": {"owner_id": "default", "feedback_event_ids": []},
        "export_scope": {"owner_id": "default", "export_ids": ["exp-1"]},
        "readiness_only_fields": ["owner_scope.team_id"],
        "boundary_comments": ["Placeholder boundaries are readiness-only and not auth complete."],
        "claims_full_multi_user": False,
        "multi_user_boundary_status": "future_readiness_only",
    }
    invalid_payload = {
        **valid_payload,
        "feedback_scope": {"owner_id": "user-b", "feedback_event_ids": []},
        "claims_full_multi_user": True,
    }

    assert validate_ownership_readiness_payload(valid_payload).is_valid

    invalid_result = validate_ownership_readiness_payload(invalid_payload)
    assert not invalid_result.is_valid
    assert any("feedback_scope.owner_id" in error for error in invalid_result.errors)
    assert any("claims_full_multi_user" in error for error in invalid_result.errors)


def test_validate_config_boundary_payload_mode_and_output_checks() -> None:
    valid_payload = {
        "schema_version": "1.0",
        "app_mode": "demo",
        "feature_flags": {
            "export_enabled": True,
            "archive_enabled": True,
            "ownership_readiness_enabled": True,
            "multi_user_auth_enabled": False,
        },
        "placeholder_flags": ["multi_user_auth_enabled"],
        "claims_production_ready": False,
        "env_values": {
            "provider_mode": "mock",
            "notification_channel": "console",
            "export_output_mode": "dry_run",
            "export_output_dir": "./tmp/jobradar_demo",
            "export_format": "json",
        },
        "env_source": {
            "provider_mode": "config",
            "notification_channel": "config",
            "export_output_mode": "config",
            "export_output_dir": "config",
            "export_format": "config",
        },
        "boundary_notes": "Demo mode is deterministic and non-production.",
    }

    invalid_payload = {
        **valid_payload,
        "claims_production_ready": True,
        "env_values": {
            **valid_payload["env_values"],
            "export_output_mode": "disabled",
        },
    }

    assert validate_config_boundary_payload(valid_payload).is_valid

    invalid_result = validate_config_boundary_payload(invalid_payload)
    assert not invalid_result.is_valid
    assert any("export_output_mode" in error for error in invalid_result.errors)
    assert any("claims_production_ready" in error for error in invalid_result.errors)
