"""Validation helpers for notification, digest, feedback, and dedup QA assets.

These checks intentionally live in QA/support layer and do not redefine shared
schema ownership.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import re
from typing import Any

from core.schemas.job import SponsorshipStatus
from core.utils.validators.scoring_validators import validate_class_label, validate_score_range

_VERSION_PATTERN = re.compile(r"^\d+\.\d+(?:\.\d+)?$")
_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")

_ALLOWED_NOTIFICATION_MODES = {"realtime", "digest", "none", "skip"}
_ALLOWED_NOTIFICATION_CHANNELS = {"console", "slack", "email"}
_ALLOWED_HISTORY_STATUSES = {"queued", "sent", "suppressed", "skipped", "failed"}
_ALLOWED_FEEDBACK_ACTIONS_QA = {
    "applied",
    "skipped",
    "bookmarked",
    "oa_received",
    "interview",
    "rejected",
    "offer",
    "saved",
    "archived",
    "flagged",
}
_FEEDBACK_ACTION_ALIASES = {
    "oa received": "oa_received",
    "oa-received": "oa_received",
    "bookmark": "bookmarked",
}


@dataclass(frozen=True)
class NotificationFeedbackValidationResult:
    """Validation result for notification/feedback QA payloads."""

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


def normalize_feedback_action(value: str) -> str:
    candidate = value.strip().lower().replace("-", " ")
    candidate = _FEEDBACK_ACTION_ALIASES.get(candidate, candidate)
    return candidate.replace(" ", "_")


def validate_notification_mode(value: Any, *, field_name: str = "mode") -> tuple[list[str], str | None]:
    if not isinstance(value, str) or not value.strip():
        return [f"{field_name}: must be a non-empty string"], None

    mode = value.strip().lower().replace("-", "_")
    if mode not in _ALLOWED_NOTIFICATION_MODES:
        allowed = ", ".join(sorted(_ALLOWED_NOTIFICATION_MODES))
        return [f"{field_name}: unsupported value '{value}' (allowed: {allowed})"], None
    return [], mode


def validate_notification_decision_snapshot(snapshot: Any, *, field_name: str = "decision_snapshot") -> list[str]:
    if not isinstance(snapshot, dict):
        return [f"{field_name}: must be an object"]

    errors: list[str] = []
    required = {"job_id", "class_label", "total_score", "sponsorship_status", "red_flags", "top_reasons"}
    missing = sorted(required - set(snapshot.keys()))
    for field in missing:
        errors.append(f"{field_name}.{field}: required")

    job_id = snapshot.get("job_id")
    if not isinstance(job_id, str) or not job_id.strip():
        errors.append(f"{field_name}.job_id: must be a non-empty string")

    label_errors, _ = validate_class_label(snapshot.get("class_label"))
    errors.extend(f"{field_name}.{error}" for error in label_errors)

    errors.extend(
        validate_score_range(
            snapshot.get("total_score"),
            field_name=f"{field_name}.total_score",
        )
    )

    sponsorship_status = snapshot.get("sponsorship_status")
    allowed_status = {status.value for status in SponsorshipStatus}
    if sponsorship_status not in allowed_status:
        allowed = ", ".join(sorted(allowed_status))
        errors.append(
            f"{field_name}.sponsorship_status: unsupported value '{sponsorship_status}' "
            f"(allowed: {allowed})"
        )

    red_flags = snapshot.get("red_flags")
    if not isinstance(red_flags, list):
        errors.append(f"{field_name}.red_flags: must be a list")
    elif not all(isinstance(flag, str) and flag.strip() for flag in red_flags):
        errors.append(f"{field_name}.red_flags: entries must be non-empty strings")

    top_reasons = snapshot.get("top_reasons")
    if not isinstance(top_reasons, list):
        errors.append(f"{field_name}.top_reasons: must be a list")
    elif not all(isinstance(reason, str) and reason.strip() for reason in top_reasons):
        errors.append(f"{field_name}.top_reasons: entries must be non-empty strings")

    return errors


def validate_preferences_snapshot(snapshot: Any, *, field_name: str = "preferences_snapshot") -> list[str]:
    if not isinstance(snapshot, dict):
        return [f"{field_name}: must be an object"]

    errors: list[str] = []
    errors.extend(
        validate_score_range(
            snapshot.get("notify_above_score"),
            field_name=f"{field_name}.notify_above_score",
        )
    )

    realtime_labels = snapshot.get("realtime_labels")
    if not isinstance(realtime_labels, list):
        errors.append(f"{field_name}.realtime_labels: must be a list")
    else:
        for index, label in enumerate(realtime_labels):
            label_errors, _ = validate_class_label(label)
            errors.extend(f"{field_name}.realtime_labels[{index}].{error}" for error in label_errors)

    digest_enabled = snapshot.get("digest_enabled")
    if not isinstance(digest_enabled, bool):
        errors.append(f"{field_name}.digest_enabled: must be a boolean")

    return errors


def validate_digest_payload(payload: dict[str, Any]) -> NotificationFeedbackValidationResult:
    errors: list[str] = []

    schema_version = payload.get("schema_version", "1.0")
    if not isinstance(schema_version, str) or not _VERSION_PATTERN.match(schema_version):
        errors.append("schema_version: invalid version string")

    digest_date = payload.get("digest_date")
    if not isinstance(digest_date, str) or not _DATE_PATTERN.match(digest_date):
        errors.append("digest_date: must be YYYY-MM-DD")

    channel = payload.get("channel")
    if channel not in _ALLOWED_NOTIFICATION_CHANNELS:
        allowed = ", ".join(sorted(_ALLOWED_NOTIFICATION_CHANNELS))
        errors.append(f"channel: unsupported value '{channel}' (allowed: {allowed})")

    max_items = payload.get("max_items")
    if max_items is not None and (not isinstance(max_items, int) or max_items <= 0):
        errors.append("max_items: must be a positive integer when provided")

    items = payload.get("items")
    if not isinstance(items, list):
        errors.append("items: must be a list")
        items = []

    seen_job_ids: set[str] = set()
    scores: list[float] = []
    for index, item in enumerate(items):
        prefix = f"items[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix}: must be an object")
            continue

        for required in ("job_id", "title", "company", "total_score", "sponsorship_status", "key_reasons"):
            if required not in item:
                errors.append(f"{prefix}.{required}: required")

        job_id = item.get("job_id")
        if not isinstance(job_id, str) or not job_id.strip():
            errors.append(f"{prefix}.job_id: must be a non-empty string")
        else:
            if job_id in seen_job_ids:
                errors.append(f"{prefix}.job_id: duplicate job_id '{job_id}'")
            seen_job_ids.add(job_id)

        for field in ("title", "company"):
            value = item.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{prefix}.{field}: must be a non-empty string")

        score = item.get("total_score")
        errors.extend(validate_score_range(score, field_name=f"{prefix}.total_score"))
        if isinstance(score, (int, float)) and not isinstance(score, bool):
            scores.append(float(score))

        sponsorship_status = item.get("sponsorship_status")
        allowed_status = {status.value for status in SponsorshipStatus}
        if sponsorship_status not in allowed_status:
            errors.append(f"{prefix}.sponsorship_status: unsupported value '{sponsorship_status}'")

        class_label = item.get("class_label")
        if class_label is not None:
            label_errors, _ = validate_class_label(class_label)
            errors.extend(f"{prefix}.{error}" for error in label_errors)

        recommended_resume = item.get("recommended_resume")
        if recommended_resume is not None and (not isinstance(recommended_resume, str) or not recommended_resume.strip()):
            errors.append(f"{prefix}.recommended_resume: must be a non-empty string when provided")

        reasons = item.get("key_reasons")
        if not isinstance(reasons, list):
            errors.append(f"{prefix}.key_reasons: must be a list of non-empty strings")
        elif not reasons:
            errors.append(f"{prefix}.key_reasons: must include at least one reason")
        elif not all(isinstance(reason, str) and reason.strip() for reason in reasons):
            errors.append(f"{prefix}.key_reasons: entries must be non-empty strings")

        red_flags = item.get("red_flags")
        if red_flags is not None:
            if not isinstance(red_flags, list):
                errors.append(f"{prefix}.red_flags: must be a list when provided")
            elif not all(isinstance(flag, str) and flag.strip() for flag in red_flags):
                errors.append(f"{prefix}.red_flags: entries must be non-empty strings")

    if max_items is not None and len(items) > max_items:
        errors.append("items: exceeds max_items limit")

    if len(scores) > 1:
        for idx in range(1, len(scores)):
            if scores[idx] > scores[idx - 1]:
                errors.append("items: must be sorted by total_score descending")
                break

    return NotificationFeedbackValidationResult(
        is_valid=not errors,
        errors=tuple(errors),
        normalized={"schema_version": schema_version, "digest_date": digest_date, "channel": channel},
    )


def validate_feedback_event_qa_payload(payload: dict[str, Any]) -> NotificationFeedbackValidationResult:
    errors: list[str] = []
    normalized: dict[str, Any] = {}

    schema_version = payload.get("schema_version", "1.0")
    if not isinstance(schema_version, str) or not _VERSION_PATTERN.match(schema_version):
        errors.append("schema_version: invalid version string")
    normalized["schema_version"] = schema_version

    for field in ("job_id", "user_id"):
        value = payload.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field}: must be a non-empty string")
        else:
            normalized[field] = value.strip()

    event_id = payload.get("event_id")
    if event_id is not None and (not isinstance(event_id, str) or not event_id.strip()):
        errors.append("event_id: must be a non-empty string when provided")
    elif isinstance(event_id, str):
        normalized["event_id"] = event_id.strip()

    action_raw = payload.get("action")
    if not isinstance(action_raw, str) or not action_raw.strip():
        errors.append("action: must be a non-empty string")
        normalized_action = None
    else:
        normalized_action = normalize_feedback_action(action_raw)
        if normalized_action not in _ALLOWED_FEEDBACK_ACTIONS_QA:
            allowed = ", ".join(sorted(_ALLOWED_FEEDBACK_ACTIONS_QA))
            errors.append(f"action: unsupported value '{action_raw}' (allowed: {allowed})")
        normalized["action"] = normalized_action

    timestamp_errors, created_at = _parse_timestamp(payload.get("created_at"), field_name="created_at")
    errors.extend(timestamp_errors)
    if created_at is not None:
        normalized["created_at"] = created_at.isoformat()

    metadata = payload.get("metadata", {})
    if not isinstance(metadata, dict):
        errors.append("metadata: must be an object when provided")
    else:
        normalized["metadata"] = metadata

    resume_used = payload.get("resume_used")
    if resume_used is not None and (not isinstance(resume_used, str) or not resume_used.strip()):
        errors.append("resume_used: must be a non-empty string when provided")

    notes = payload.get("notes")
    if notes is not None and (not isinstance(notes, str) or not notes.strip()):
        errors.append("notes: must be a non-empty string when provided")

    return NotificationFeedbackValidationResult(
        is_valid=not errors,
        errors=tuple(errors),
        normalized=normalized,
    )


def validate_notification_history_entry(payload: dict[str, Any]) -> NotificationFeedbackValidationResult:
    errors: list[str] = []

    schema_version = payload.get("schema_version", "1.0")
    if not isinstance(schema_version, str) or not _VERSION_PATTERN.match(schema_version):
        errors.append("schema_version: invalid version string")

    for field in ("history_id", "job_id", "dedup_key"):
        value = payload.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field}: must be a non-empty string")

    mode_errors, mode = validate_notification_mode(payload.get("mode"), field_name="mode")
    errors.extend(mode_errors)

    channel = payload.get("channel")
    if channel not in _ALLOWED_NOTIFICATION_CHANNELS:
        allowed = ", ".join(sorted(_ALLOWED_NOTIFICATION_CHANNELS))
        errors.append(f"channel: unsupported value '{channel}' (allowed: {allowed})")

    status = payload.get("status")
    if status not in _ALLOWED_HISTORY_STATUSES:
        allowed = ", ".join(sorted(_ALLOWED_HISTORY_STATUSES))
        errors.append(f"status: unsupported value '{status}' (allowed: {allowed})")

    created_errors, created_at = _parse_timestamp(payload.get("created_at"), field_name="created_at")
    errors.extend(created_errors)

    sent_at_raw = payload.get("sent_at")
    sent_at = None
    if sent_at_raw is not None:
        sent_errors, sent_at = _parse_timestamp(sent_at_raw, field_name="sent_at")
        errors.extend(sent_errors)

    if status == "sent" and sent_at is None:
        errors.append("sent_at: required when status is 'sent'")

    if created_at is not None and sent_at is not None and sent_at < created_at:
        errors.append("sent_at: must be greater than or equal to created_at")

    reason = payload.get("reason")
    if reason is not None and (not isinstance(reason, str) or not reason.strip()):
        errors.append("reason: must be a non-empty string when provided")

    return NotificationFeedbackValidationResult(
        is_valid=not errors,
        errors=tuple(errors),
        normalized={"mode": mode, "status": status, "channel": channel},
    )


def validate_dedup_metadata(payload: dict[str, Any]) -> NotificationFeedbackValidationResult:
    errors: list[str] = []

    for field in ("job_id", "canonical_identity", "dedup_key"):
        value = payload.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field}: must be a non-empty string")

    mode_errors, mode = validate_notification_mode(payload.get("mode"), field_name="mode")
    errors.extend(mode_errors)

    prev = payload.get("previous_notifications", [])
    if not isinstance(prev, list):
        errors.append("previous_notifications: must be a list")
        prev = []

    for index, entry in enumerate(prev):
        prefix = f"previous_notifications[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{prefix}: must be an object")
            continue

        for required in ("mode", "sent_at"):
            if required not in entry:
                errors.append(f"{prefix}.{required}: required")

        entry_mode_errors, _ = validate_notification_mode(entry.get("mode"), field_name=f"{prefix}.mode")
        errors.extend(entry_mode_errors)

        sent_errors, _ = _parse_timestamp(entry.get("sent_at"), field_name=f"{prefix}.sent_at")
        errors.extend(sent_errors)

        if "score" in entry:
            errors.extend(validate_score_range(entry.get("score"), field_name=f"{prefix}.score"))

    cooldown_seconds = payload.get("cooldown_seconds")
    if cooldown_seconds is not None and (not isinstance(cooldown_seconds, int) or cooldown_seconds < 0):
        errors.append("cooldown_seconds: must be an integer >= 0 when provided")

    elapsed_seconds = payload.get("elapsed_seconds")
    if elapsed_seconds is not None and (not isinstance(elapsed_seconds, int) or elapsed_seconds < 0):
        errors.append("elapsed_seconds: must be an integer >= 0 when provided")

    if (
        isinstance(cooldown_seconds, int)
        and isinstance(elapsed_seconds, int)
        and elapsed_seconds < cooldown_seconds
        and payload.get("should_send_override") is True
    ):
        errors.append("should_send_override: cannot be true inside cooldown window")

    return NotificationFeedbackValidationResult(
        is_valid=not errors,
        errors=tuple(errors),
        normalized={"mode": mode, "previous_count": len(prev)},
    )
