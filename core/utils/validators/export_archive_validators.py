"""Validation helpers for export/archive/readiness QA assets.

These checks intentionally stay in the QA layer and should not be interpreted as
shared schema ownership.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import re
from typing import Any

from core.utils.validators.scoring_validators import validate_score_range

_VERSION_PATTERN = re.compile(r"^\d+\.\d+(?:\.\d+)?$")
_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")

_ALLOWED_EXPORT_TYPES = {
    "job_decision_export",
    "digest_export",
    "feedback_history_export",
    "summary_export",
    "partial_sparse_export",
    "placeholder_heavy_export",
}
_ALLOWED_SCOPE_MODES = {
    "single_user_placeholder",
    "multi_user_readiness_placeholder",
    "single_user",
}
_ALLOWED_READINESS_STATUSES = {
    "readiness_only",
    "partial",
    "future_multi_user",
    "stable_single_user",
}
_ALLOWED_MULTI_USER_BOUNDARY_STATUSES = {
    "future_readiness_only",
    "partial_foundation",
    "implemented",
}
_ALLOWED_APP_MODES = {"local_dev", "demo"}
_ALLOWED_PROVIDER_MODES = {"mock", "openai", "anthropic", "disabled"}
_ALLOWED_NOTIFICATION_CHANNELS = {"console", "slack", "email", "disabled"}
_ALLOWED_OUTPUT_MODES = {"filesystem", "dry_run", "disabled"}
_ALLOWED_EXPORT_FORMATS = {"json", "jsonl", "ndjson"}
_ALLOWED_ENV_SOURCES = {"env", "config", "default"}


@dataclass(frozen=True)
class ExportArchiveValidationResult:
    """Validation result for export/archive/readiness payloads."""

    is_valid: bool
    errors: tuple[str, ...]
    normalized: dict[str, Any] | None = None


def _parse_timestamp(value: Any, *, field_name: str) -> tuple[list[str], datetime | None]:
    if isinstance(value, datetime):
        dt = value
    elif isinstance(value, str) and value.strip():
        text = value.strip()
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        try:
            dt = datetime.fromisoformat(text)
        except ValueError:
            return [f"{field_name}: invalid ISO-8601 timestamp"], None
    else:
        return [f"{field_name}: must be an ISO-8601 string or datetime"], None

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return [], dt


def _ensure_non_empty_string(value: Any, *, field_name: str) -> list[str]:
    if not isinstance(value, str) or not value.strip():
        return [f"{field_name}: must be a non-empty string"]
    return []


def _ensure_string_list(value: Any, *, field_name: str) -> list[str]:
    if not isinstance(value, list):
        return [f"{field_name}: must be a list of non-empty strings"]

    errors: list[str] = []
    seen: set[str] = set()
    for index, entry in enumerate(value):
        if not isinstance(entry, str) or not entry.strip():
            errors.append(f"{field_name}[{index}]: must be a non-empty string")
            continue
        normalized = entry.strip()
        if normalized in seen:
            errors.append(f"{field_name}[{index}]: duplicate value '{normalized}'")
        seen.add(normalized)
    return errors


def _validate_owner_scope(scope: Any) -> tuple[list[str], str | None, str | None]:
    if not isinstance(scope, dict):
        return ["owner_scope: must be an object"], None, None

    errors: list[str] = []
    owner_id = scope.get("owner_id")
    errors.extend(_ensure_non_empty_string(owner_id, field_name="owner_scope.owner_id"))

    scope_mode = scope.get("scope_mode")
    if scope_mode not in _ALLOWED_SCOPE_MODES:
        allowed = ", ".join(sorted(_ALLOWED_SCOPE_MODES))
        errors.append(
            f"owner_scope.scope_mode: unsupported value '{scope_mode}' (allowed: {allowed})"
        )

    readiness_status = scope.get("readiness_status")
    if readiness_status not in _ALLOWED_READINESS_STATUSES:
        allowed = ", ".join(sorted(_ALLOWED_READINESS_STATUSES))
        errors.append(
            "owner_scope.readiness_status: "
            f"unsupported value '{readiness_status}' (allowed: {allowed})"
        )

    readiness_notes = scope.get("readiness_notes")
    placeholder_mode = scope_mode in {
        "single_user_placeholder",
        "multi_user_readiness_placeholder",
    }
    if placeholder_mode or readiness_status in {"readiness_only", "future_multi_user"}:
        if not isinstance(readiness_notes, str) or not readiness_notes.strip():
            errors.append(
                "owner_scope.readiness_notes: required non-empty note for placeholder/readiness-only mode"
            )

    normalized_owner_id = owner_id.strip() if isinstance(owner_id, str) else None
    return errors, normalized_owner_id, scope_mode if isinstance(scope_mode, str) else None


def _validate_entity_links(links: Any, *, owner_id: str | None) -> list[str]:
    if not isinstance(links, dict):
        return ["entity_links: must be an object"]

    errors: list[str] = []

    link_owner = links.get("owner_id")
    errors.extend(_ensure_non_empty_string(link_owner, field_name="entity_links.owner_id"))
    if owner_id is not None and isinstance(link_owner, str) and link_owner.strip() != owner_id:
        errors.append("entity_links.owner_id: must match owner_scope.owner_id")

    for key in ("job_ids", "resume_ids", "feedback_event_ids"):
        errors.extend(_ensure_string_list(links.get(key), field_name=f"entity_links.{key}"))

    return errors


def _record_timestamp(record: dict[str, Any], *, prefix: str) -> tuple[list[str], datetime | None]:
    for field in ("decided_at", "created_at", "updated_at", "exported_at"):
        if field in record:
            return _parse_timestamp(record.get(field), field_name=f"{prefix}.{field}")
    return [], None


def _validate_export_records(
    export_type: str,
    records: Any,
    *,
    owner_id: str | None,
    entity_links: dict[str, Any] | None,
) -> tuple[list[str], set[str], set[str], list[datetime]]:
    errors: list[str] = []
    job_ids: set[str] = set()
    feedback_ids: set[str] = set()
    record_times: list[datetime] = []

    if not isinstance(records, list):
        return ["records: must be a list"], job_ids, feedback_ids, record_times

    if export_type in {
        "job_decision_export",
        "digest_export",
        "feedback_history_export",
        "partial_sparse_export",
        "placeholder_heavy_export",
    } and len(records) == 0:
        errors.append("records: must include at least one record")

    for index, record in enumerate(records):
        prefix = f"records[{index}]"
        if not isinstance(record, dict):
            errors.append(f"{prefix}: must be an object")
            continue

        errors.extend(_ensure_non_empty_string(record.get("record_id"), field_name=f"{prefix}.record_id"))

        if "owner_id" in record:
            errors.extend(_ensure_non_empty_string(record.get("owner_id"), field_name=f"{prefix}.owner_id"))
            if owner_id is not None and isinstance(record.get("owner_id"), str):
                if record["owner_id"].strip() != owner_id:
                    errors.append(f"{prefix}.owner_id: must match owner_scope.owner_id")

        ts_errors, record_dt = _record_timestamp(record, prefix=prefix)
        errors.extend(ts_errors)
        if record_dt is not None:
            record_times.append(record_dt)

        if export_type in {"job_decision_export", "partial_sparse_export", "placeholder_heavy_export"}:
            for key in ("job_id", "classification", "sponsorship_status", "decided_at"):
                errors.extend(_ensure_non_empty_string(record.get(key), field_name=f"{prefix}.{key}"))
            errors.extend(validate_score_range(record.get("total_score"), field_name=f"{prefix}.total_score"))
            if isinstance(record.get("job_id"), str):
                job_ids.add(record["job_id"].strip())

        if export_type == "digest_export":
            digest_date = record.get("digest_date")
            if not isinstance(digest_date, str) or not _DATE_PATTERN.match(digest_date):
                errors.append(f"{prefix}.digest_date: must be YYYY-MM-DD")
            items = record.get("items")
            if not isinstance(items, list) or not items:
                errors.append(f"{prefix}.items: must be a non-empty list")
            else:
                for item_idx, item in enumerate(items):
                    item_prefix = f"{prefix}.items[{item_idx}]"
                    if not isinstance(item, dict):
                        errors.append(f"{item_prefix}: must be an object")
                        continue
                    for key in ("job_id", "classification"):
                        errors.extend(_ensure_non_empty_string(item.get(key), field_name=f"{item_prefix}.{key}"))
                    errors.extend(
                        validate_score_range(item.get("total_score"), field_name=f"{item_prefix}.total_score")
                    )
                    if isinstance(item.get("job_id"), str):
                        job_ids.add(item["job_id"].strip())

        if export_type == "feedback_history_export":
            for key in ("event_id", "job_id", "action", "created_at"):
                errors.extend(_ensure_non_empty_string(record.get(key), field_name=f"{prefix}.{key}"))
            if isinstance(record.get("event_id"), str):
                feedback_ids.add(record["event_id"].strip())
            if isinstance(record.get("job_id"), str):
                job_ids.add(record["job_id"].strip())

    if isinstance(entity_links, dict):
        link_job_ids = {
            job_id.strip()
            for job_id in entity_links.get("job_ids", [])
            if isinstance(job_id, str) and job_id.strip()
        }
        if job_ids and not job_ids.issubset(link_job_ids):
            errors.append("entity_links.job_ids: must cover all job_ids referenced in records")

        link_feedback_ids = {
            event_id.strip()
            for event_id in entity_links.get("feedback_event_ids", [])
            if isinstance(event_id, str) and event_id.strip()
        }
        if feedback_ids and not feedback_ids.issubset(link_feedback_ids):
            errors.append(
                "entity_links.feedback_event_ids: must cover all event_ids referenced in records"
            )

    return errors, job_ids, feedback_ids, record_times


def validate_export_archive_payload(payload: dict[str, Any]) -> ExportArchiveValidationResult:
    """Validate export/archive payload contract in QA layer."""
    errors: list[str] = []
    normalized: dict[str, Any] = {}

    schema_version = payload.get("schema_version")
    if not isinstance(schema_version, str) or not _VERSION_PATTERN.match(schema_version):
        errors.append("schema_version: invalid version string")
    else:
        normalized["schema_version"] = schema_version

    export_type = payload.get("export_type")
    if export_type not in _ALLOWED_EXPORT_TYPES:
        allowed = ", ".join(sorted(_ALLOWED_EXPORT_TYPES))
        errors.append(f"export_type: unsupported value '{export_type}' (allowed: {allowed})")

    errors.extend(_ensure_non_empty_string(payload.get("export_id"), field_name="export_id"))

    generated_errors, generated_at = _parse_timestamp(payload.get("generated_at"), field_name="generated_at")
    errors.extend(generated_errors)

    owner_errors, owner_id, _scope_mode = _validate_owner_scope(payload.get("owner_scope"))
    errors.extend(owner_errors)

    entity_links = payload.get("entity_links")
    errors.extend(_validate_entity_links(entity_links, owner_id=owner_id))

    if "latest_snapshot_generated_at" in payload:
        latest_errors, latest_dt = _parse_timestamp(
            payload.get("latest_snapshot_generated_at"),
            field_name="latest_snapshot_generated_at",
        )
        errors.extend(latest_errors)
        if latest_dt is not None and generated_at is not None and latest_dt > generated_at:
            errors.append("latest_snapshot_generated_at: must be <= generated_at")

    window = payload.get("historical_window")
    window_start = None
    window_end = None
    if window is not None:
        if not isinstance(window, dict):
            errors.append("historical_window: must be an object when provided")
        else:
            start_errors, window_start = _parse_timestamp(
                window.get("start_at"),
                field_name="historical_window.start_at",
            )
            end_errors, window_end = _parse_timestamp(
                window.get("end_at"),
                field_name="historical_window.end_at",
            )
            errors.extend(start_errors)
            errors.extend(end_errors)
            if window_start is not None and window_end is not None and window_start > window_end:
                errors.append("historical_window: start_at must be <= end_at")

    records = payload.get("records")
    record_times: list[datetime] = []
    if export_type == "summary_export" and records is None:
        pass
    else:
        record_errors, _job_ids, _feedback_ids, record_times = _validate_export_records(
            export_type if isinstance(export_type, str) else "",
            records,
            owner_id=owner_id,
            entity_links=entity_links if isinstance(entity_links, dict) else None,
        )
        errors.extend(record_errors)

    if window_start is not None and window_end is not None and record_times:
        for idx, record_dt in enumerate(record_times):
            if record_dt < window_start or record_dt > window_end:
                errors.append(
                    f"records[{idx}]: timestamp must fall within historical_window"
                )

    if export_type == "summary_export":
        summary = payload.get("summary")
        if not isinstance(summary, dict):
            errors.append("summary: required object for summary_export")
        else:
            required_ints = {
                "total_jobs",
                "total_decisions",
                "total_feedback_events",
                "qualified_count",
                "stretch_count",
                "low_chance_count",
                "blocked_count",
            }
            for key in required_ints:
                value = summary.get(key)
                if not isinstance(value, int) or value < 0:
                    errors.append(f"summary.{key}: must be an integer >= 0")

    if export_type == "partial_sparse_export":
        sparse_fields = payload.get("sparse_fields")
        errors.extend(_ensure_string_list(sparse_fields, field_name="sparse_fields"))

    if export_type == "placeholder_heavy_export":
        readiness_fields = payload.get("readiness_only_fields")
        errors.extend(_ensure_string_list(readiness_fields, field_name="readiness_only_fields"))
        errors.extend(
            _ensure_non_empty_string(
                payload.get("placeholder_honesty_note"),
                field_name="placeholder_honesty_note",
            )
        )

    production_ready = payload.get("production_ready")
    if not isinstance(production_ready, bool):
        errors.append("production_ready: must be a boolean")

    if isinstance(payload.get("owner_scope"), dict):
        readiness_status = payload["owner_scope"].get("readiness_status")
        if production_ready is True and readiness_status in {"readiness_only", "future_multi_user"}:
            errors.append(
                "production_ready: must be false for readiness_only/future_multi_user exports"
            )

    export_format = payload.get("export_format")
    if export_format is not None and export_format not in _ALLOWED_EXPORT_FORMATS:
        allowed = ", ".join(sorted(_ALLOWED_EXPORT_FORMATS))
        errors.append(
            f"export_format: unsupported value '{export_format}' (allowed: {allowed})"
        )

    normalized.update(
        {
            "export_type": export_type,
            "export_id": payload.get("export_id"),
            "owner_id": owner_id,
        }
    )

    return ExportArchiveValidationResult(
        is_valid=not errors,
        errors=tuple(errors),
        normalized=normalized,
    )


def validate_ownership_readiness_payload(payload: dict[str, Any]) -> ExportArchiveValidationResult:
    """Validate ownership-readiness sanity payloads (QA scope)."""
    errors: list[str] = []
    normalized: dict[str, Any] = {}

    schema_version = payload.get("schema_version")
    if not isinstance(schema_version, str) or not _VERSION_PATTERN.match(schema_version):
        errors.append("schema_version: invalid version string")

    owner_errors, owner_id, scope_mode = _validate_owner_scope(payload.get("owner_scope"))
    errors.extend(owner_errors)

    for scope_name in ("preferences_scope", "resume_scope", "feedback_scope", "export_scope"):
        scope = payload.get(scope_name)
        if not isinstance(scope, dict):
            errors.append(f"{scope_name}: must be an object")
            continue

        scope_owner = scope.get("owner_id")
        errors.extend(_ensure_non_empty_string(scope_owner, field_name=f"{scope_name}.owner_id"))
        if owner_id is not None and isinstance(scope_owner, str) and scope_owner.strip() != owner_id:
            errors.append(f"{scope_name}.owner_id: must match owner_scope.owner_id")

    readiness_fields = payload.get("readiness_only_fields")
    errors.extend(_ensure_string_list(readiness_fields, field_name="readiness_only_fields"))

    boundary_comments = payload.get("boundary_comments")
    errors.extend(_ensure_string_list(boundary_comments, field_name="boundary_comments"))

    if isinstance(boundary_comments, list) and boundary_comments:
        comments_text = " ".join(
            comment.strip().lower() for comment in boundary_comments if isinstance(comment, str)
        )
        if (
            scope_mode in {"single_user_placeholder", "multi_user_readiness_placeholder"}
            and "placeholder" not in comments_text
            and "readiness" not in comments_text
        ):
            errors.append(
                "boundary_comments: placeholder/readiness modes should be explicitly documented"
            )

    claims_full_multi_user = payload.get("claims_full_multi_user")
    if not isinstance(claims_full_multi_user, bool):
        errors.append("claims_full_multi_user: must be a boolean")

    boundary_status = payload.get("multi_user_boundary_status")
    if boundary_status not in _ALLOWED_MULTI_USER_BOUNDARY_STATUSES:
        allowed = ", ".join(sorted(_ALLOWED_MULTI_USER_BOUNDARY_STATUSES))
        errors.append(
            "multi_user_boundary_status: "
            f"unsupported value '{boundary_status}' (allowed: {allowed})"
        )

    if claims_full_multi_user is True and boundary_status != "implemented":
        errors.append(
            "claims_full_multi_user: cannot be true unless multi_user_boundary_status is 'implemented'"
        )

    if (
        scope_mode in {"single_user_placeholder", "multi_user_readiness_placeholder"}
        and claims_full_multi_user is True
    ):
        errors.append("claims_full_multi_user: placeholder scope_mode cannot claim full multi-user")

    if boundary_status == "implemented" and scope_mode in {
        "single_user_placeholder",
        "multi_user_readiness_placeholder",
    }:
        errors.append("multi_user_boundary_status: implemented cannot use placeholder scope_mode")

    normalized["owner_id"] = owner_id
    normalized["scope_mode"] = scope_mode

    return ExportArchiveValidationResult(
        is_valid=not errors,
        errors=tuple(errors),
        normalized=normalized,
    )


def validate_config_boundary_payload(payload: dict[str, Any]) -> ExportArchiveValidationResult:
    """Validate config/mode boundary assumptions for QA notes and fixtures."""
    errors: list[str] = []
    normalized: dict[str, Any] = {}

    schema_version = payload.get("schema_version")
    if not isinstance(schema_version, str) or not _VERSION_PATTERN.match(schema_version):
        errors.append("schema_version: invalid version string")

    app_mode = payload.get("app_mode")
    if app_mode not in _ALLOWED_APP_MODES:
        allowed = ", ".join(sorted(_ALLOWED_APP_MODES))
        errors.append(f"app_mode: unsupported value '{app_mode}' (allowed: {allowed})")

    feature_flags = payload.get("feature_flags")
    if not isinstance(feature_flags, dict):
        errors.append("feature_flags: must be an object")
        feature_flags = {}

    required_flags = {
        "export_enabled",
        "archive_enabled",
        "ownership_readiness_enabled",
        "multi_user_auth_enabled",
    }
    for flag in required_flags:
        if flag not in feature_flags:
            errors.append(f"feature_flags.{flag}: required")
        elif not isinstance(feature_flags.get(flag), bool):
            errors.append(f"feature_flags.{flag}: must be a boolean")

    placeholder_flags = payload.get("placeholder_flags", [])
    errors.extend(_ensure_string_list(placeholder_flags, field_name="placeholder_flags"))

    claims_production_ready = payload.get("claims_production_ready")
    if not isinstance(claims_production_ready, bool):
        errors.append("claims_production_ready: must be a boolean")

    env_values = payload.get("env_values")
    if not isinstance(env_values, dict):
        errors.append("env_values: must be an object")
        env_values = {}

    provider_mode = env_values.get("provider_mode")
    if provider_mode not in _ALLOWED_PROVIDER_MODES:
        allowed = ", ".join(sorted(_ALLOWED_PROVIDER_MODES))
        errors.append(f"env_values.provider_mode: unsupported value '{provider_mode}' (allowed: {allowed})")

    channel = env_values.get("notification_channel")
    if channel not in _ALLOWED_NOTIFICATION_CHANNELS:
        allowed = ", ".join(sorted(_ALLOWED_NOTIFICATION_CHANNELS))
        errors.append(
            f"env_values.notification_channel: unsupported value '{channel}' (allowed: {allowed})"
        )

    output_mode = env_values.get("export_output_mode")
    if output_mode not in _ALLOWED_OUTPUT_MODES:
        allowed = ", ".join(sorted(_ALLOWED_OUTPUT_MODES))
        errors.append(
            f"env_values.export_output_mode: unsupported value '{output_mode}' (allowed: {allowed})"
        )

    output_dir = env_values.get("export_output_dir")
    if not isinstance(output_dir, str):
        errors.append("env_values.export_output_dir: must be a string")
    elif output_mode == "filesystem" and not output_dir.strip():
        errors.append("env_values.export_output_dir: required non-empty path for filesystem mode")

    export_format = env_values.get("export_format")
    if export_format not in _ALLOWED_EXPORT_FORMATS:
        allowed = ", ".join(sorted(_ALLOWED_EXPORT_FORMATS))
        errors.append(
            f"env_values.export_format: unsupported value '{export_format}' (allowed: {allowed})"
        )

    env_source = payload.get("env_source")
    if not isinstance(env_source, dict):
        errors.append("env_source: must be an object")
    else:
        for key in ("provider_mode", "notification_channel", "export_output_mode", "export_output_dir", "export_format"):
            source = env_source.get(key)
            if source not in _ALLOWED_ENV_SOURCES:
                allowed = ", ".join(sorted(_ALLOWED_ENV_SOURCES))
                errors.append(f"env_source.{key}: unsupported value '{source}' (allowed: {allowed})")

    notes = payload.get("boundary_notes")
    if not isinstance(notes, str) or not notes.strip():
        errors.append("boundary_notes: must be a non-empty string")

    if feature_flags.get("export_enabled") is True and output_mode == "disabled":
        errors.append("env_values.export_output_mode: cannot be 'disabled' when export_enabled=true")

    if app_mode == "demo" and provider_mode == "disabled":
        errors.append("env_values.provider_mode: demo mode cannot use disabled provider_mode")

    if claims_production_ready is True:
        has_placeholder_enabled = any(
            isinstance(flag, str)
            and feature_flags.get(flag) is False
            for flag in placeholder_flags
        )
        if has_placeholder_enabled:
            errors.append(
                "claims_production_ready: cannot be true while placeholder_flags remain disabled"
            )

    normalized["app_mode"] = app_mode
    normalized["output_mode"] = output_mode

    return ExportArchiveValidationResult(
        is_valid=not errors,
        errors=tuple(errors),
        normalized=normalized,
    )
