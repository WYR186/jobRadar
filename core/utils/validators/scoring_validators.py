"""Validation helpers for scoring/classification/routing QA assets.

These helpers validate output shape and sanity checks without changing shared
schema ownership.
"""
from __future__ import annotations

from datetime import datetime, timezone
import re
from dataclasses import dataclass
from typing import Any

_LABEL_NORMALIZER = re.compile(r"[\s\-]+")
_VERSION_PATTERN = re.compile(r"^\d+\.\d+(?:\.\d+)?$")
_RESUME_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{1,63}$")
_RED_FLAG_CODE_PATTERN = re.compile(r"^[a-z0-9_]+$")

_ALLOWED_CLASS_LABELS = {"qualified", "stretch", "low_chance"}
_ALLOWED_RESUME_VARIANTS = {"swe", "ml", "data", "systems"}
_ALLOWED_RED_FLAG_SEVERITIES = {"low", "medium", "high"}

_CLASS_LABEL_ALIASES = {
    "qualified": "qualified",
    "stretch": "stretch",
    "low_chance": "low_chance",
    "lowchance": "low_chance",
    "low chance": "low_chance",
    "low-chance": "low_chance",
}

_MIN_EXPLANATION_COUNT_BY_LABEL = {
    "qualified": 2,
    "stretch": 1,
    "low_chance": 1,
}


@dataclass(frozen=True)
class ScoringValidationResult:
    """Validation result for scoring/classification decision payloads."""

    is_valid: bool
    errors: tuple[str, ...]
    normalized_label: str | None = None


def normalize_class_label(value: str) -> str:
    candidate = value.strip().lower()
    candidate = _LABEL_NORMALIZER.sub("_", candidate)
    return _CLASS_LABEL_ALIASES.get(candidate, candidate)


def allowed_class_labels() -> set[str]:
    return set(_ALLOWED_CLASS_LABELS)


def validate_class_label(
    value: Any,
    *,
    field_name: str = "class_label",
) -> tuple[list[str], str | None]:
    if not isinstance(value, str) or not value.strip():
        return [f"{field_name}: must be a non-empty string"], None

    normalized = normalize_class_label(value)
    if normalized not in _ALLOWED_CLASS_LABELS:
        allowed = ", ".join(sorted(_ALLOWED_CLASS_LABELS))
        return [f"{field_name}: unsupported value '{value}' (allowed: {allowed})"], None

    return [], normalized


def validate_score_range(value: Any, *, field_name: str) -> list[str]:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return [f"{field_name}: must be a numeric value in [0.0, 1.0]"]
    if not 0.0 <= float(value) <= 1.0:
        return [f"{field_name}: must be between 0.0 and 1.0"]
    return []


def validate_best_resume_id(
    value: Any,
    *,
    field_name: str = "best_resume_id",
) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, str) or not value.strip():
        return [f"{field_name}: must be a non-empty string when provided"]
    if not _RESUME_ID_PATTERN.match(value.strip()):
        return [f"{field_name}: invalid identifier format '{value}'"]
    return []


def validate_explanation_payload(
    value: Any,
    *,
    class_label: str | None,
    field_name: str = "explanations",
) -> list[str]:
    if not isinstance(value, list):
        return [f"{field_name}: must be a list of non-empty strings"]

    errors: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str) or not item.strip():
            errors.append(f"{field_name}[{index}]: must be a non-empty string")

    if class_label in _MIN_EXPLANATION_COUNT_BY_LABEL:
        min_count = _MIN_EXPLANATION_COUNT_BY_LABEL[class_label]
        if len(value) < min_count:
            errors.append(
                f"{field_name}: class_label '{class_label}' requires at least {min_count} explanation(s)"
            )
    return errors


def validate_route_score_list(
    value: Any,
    *,
    best_resume_id: str | None,
    field_name: str = "route_scores",
) -> list[str]:
    if not isinstance(value, list):
        return [f"{field_name}: must be a list"]

    errors: list[str] = []
    seen_resume_ids: set[str] = set()
    parsed: list[dict[str, Any]] = []

    for index, item in enumerate(value):
        prefix = f"{field_name}[{index}]"

        if not isinstance(item, dict):
            errors.append(f"{prefix}: must be an object")
            continue

        for required in ("resume_id", "score", "active"):
            if required not in item:
                errors.append(f"{prefix}.{required}: required")

        resume_id = item.get("resume_id")
        score = item.get("score")
        active = item.get("active")

        if not isinstance(resume_id, str) or not resume_id.strip():
            errors.append(f"{prefix}.resume_id: must be a non-empty string")
        else:
            normalized_id = resume_id.strip()
            if not _RESUME_ID_PATTERN.match(normalized_id):
                errors.append(f"{prefix}.resume_id: invalid format '{resume_id}'")
            if normalized_id in seen_resume_ids:
                errors.append(f"{prefix}.resume_id: duplicate resume id '{normalized_id}'")
            seen_resume_ids.add(normalized_id)

        errors.extend(validate_score_range(score, field_name=f"{prefix}.score"))

        if not isinstance(active, bool):
            errors.append(f"{prefix}.active: must be a boolean")

        resume_variant = item.get("resume_variant")
        if resume_variant is not None:
            if not isinstance(resume_variant, str) or not resume_variant.strip():
                errors.append(f"{prefix}.resume_variant: must be a non-empty string when provided")
            elif resume_variant not in _ALLOWED_RESUME_VARIANTS:
                allowed = ", ".join(sorted(_ALLOWED_RESUME_VARIANTS))
                errors.append(
                    f"{prefix}.resume_variant: unsupported value '{resume_variant}' (allowed: {allowed})"
                )

        parsed.append({"resume_id": resume_id, "score": score, "active": active})

    if not errors and parsed:
        for idx in range(1, len(parsed)):
            prev_score = float(parsed[idx - 1]["score"])
            current_score = float(parsed[idx]["score"])
            if current_score > prev_score:
                errors.append(
                    f"{field_name}: must be sorted by descending score (index {idx - 1} -> {idx})"
                )
                break

    if best_resume_id is not None:
        if not value:
            errors.append(f"{field_name}: cannot be empty when best_resume_id is provided")
        else:
            matches = [
                entry
                for entry in parsed
                if isinstance(entry.get("resume_id"), str)
                and entry["resume_id"].strip() == best_resume_id
            ]
            if not matches:
                errors.append(
                    f"{field_name}: best_resume_id '{best_resume_id}' is not present in route list"
                )
            else:
                if not isinstance(matches[0].get("active"), bool) or not matches[0]["active"]:
                    errors.append(
                        f"{field_name}: best_resume_id '{best_resume_id}' must reference an active resume"
                    )

    return errors


def validate_red_flag_payload(
    value: Any,
    *,
    field_name: str = "red_flags",
) -> list[str]:
    if not isinstance(value, list):
        return [f"{field_name}: must be a list"]

    errors: list[str] = []
    for index, item in enumerate(value):
        prefix = f"{field_name}[{index}]"

        if not isinstance(item, dict):
            errors.append(f"{prefix}: must be an object")
            continue

        for required in ("code", "severity", "message"):
            if required not in item:
                errors.append(f"{prefix}.{required}: required")

        code = item.get("code")
        severity = item.get("severity")
        message = item.get("message")

        if not isinstance(code, str) or not code.strip():
            errors.append(f"{prefix}.code: must be a non-empty string")
        elif not _RED_FLAG_CODE_PATTERN.match(code):
            errors.append(f"{prefix}.code: must use snake_case lowercase format")

        if severity not in _ALLOWED_RED_FLAG_SEVERITIES:
            allowed = ", ".join(sorted(_ALLOWED_RED_FLAG_SEVERITIES))
            errors.append(
                f"{prefix}.severity: unsupported value '{severity}' (allowed: {allowed})"
            )

        if not isinstance(message, str) or not message.strip():
            errors.append(f"{prefix}.message: must be a non-empty string")

    return errors


def _parse_iso_timestamp(value: Any, *, field_name: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, str) or not value.strip():
        return [f"{field_name}: must be an ISO-8601 string when provided"]
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return [f"{field_name}: invalid ISO-8601 timestamp"]
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return []


def validate_resume_route_payload(payload: dict[str, Any]) -> ScoringValidationResult:
    """Validate resume routing payload shape used by QA contract/regression checks.

    Current assumptions (pending shared contract freeze):
    - `route_scores` and `best_resume_id` are QA-layer route payload fields.
    - Shared scoring schema may embed these fields in `ScoreResult`, but this
      helper keeps route-only checks reusable across regression suites.
    """
    errors: list[str] = []

    schema_version = payload.get("schema_version")
    if not isinstance(schema_version, str) or not _VERSION_PATTERN.match(schema_version):
        errors.append("schema_version: invalid version string")

    scoring_version = payload.get("scoring_version")
    if not isinstance(scoring_version, str) or not _VERSION_PATTERN.match(scoring_version):
        errors.append("scoring_version: invalid version string")

    job_id = payload.get("job_id")
    if not isinstance(job_id, str) or not job_id.strip():
        errors.append("job_id: must be a non-empty string")

    user_id = payload.get("user_id")
    if user_id is not None and (not isinstance(user_id, str) or not user_id.strip()):
        errors.append("user_id: must be a non-empty string when provided")

    best_resume_id_raw = payload.get("best_resume_id")
    errors.extend(validate_best_resume_id(best_resume_id_raw))
    best_resume_id = (
        best_resume_id_raw.strip()
        if isinstance(best_resume_id_raw, str)
        else best_resume_id_raw
    )

    route_scores = payload.get("route_scores")
    errors.extend(
        validate_route_score_list(
            route_scores,
            best_resume_id=best_resume_id,
            field_name="route_scores",
        )
    )

    if isinstance(route_scores, list):
        if route_scores and best_resume_id is None:
            errors.append("best_resume_id: required when route_scores are present")
        if route_scores and not any(
            isinstance(entry, dict) and entry.get("active") is True
            for entry in route_scores
        ):
            errors.append("route_scores: must include at least one active route candidate")

    selected_reason = payload.get("selected_resume_reason")
    if best_resume_id is not None:
        if not isinstance(selected_reason, str) or not selected_reason.strip():
            errors.append(
                "selected_resume_reason: required and must be non-empty when best_resume_id is present"
            )
    elif selected_reason is not None and (not isinstance(selected_reason, str) or not selected_reason.strip()):
        errors.append("selected_resume_reason: must be a non-empty string when provided")

    errors.extend(_parse_iso_timestamp(payload.get("generated_at"), field_name="generated_at"))

    decision_label = payload.get("decision_label")
    normalized_label = None
    if decision_label is not None:
        label_errors, normalized_label = validate_class_label(
            decision_label,
            field_name="decision_label",
        )
        errors.extend(label_errors)

    return ScoringValidationResult(
        is_valid=not errors,
        errors=tuple(errors),
        normalized_label=normalized_label,
    )


def validate_scoring_decision_payload(payload: dict[str, Any]) -> ScoringValidationResult:
    """Validate scoring decision payload shape used by regression/QA tests.

    Current assumptions (pending shared contract freeze):
    - `class_label`, `best_resume_id`, `route_scores`, and `red_flags` are
      validated as QA-layer contract fields.
    - Shared `ScoreResult` schema remains unchanged and independently validated.
    """
    errors: list[str] = []

    schema_version = payload.get("schema_version")
    if not isinstance(schema_version, str) or not _VERSION_PATTERN.match(schema_version):
        errors.append("schema_version: invalid version string")

    scoring_version = payload.get("scoring_version")
    if not isinstance(scoring_version, str) or not _VERSION_PATTERN.match(scoring_version):
        errors.append("scoring_version: invalid version string")

    class_label_errors, normalized_label = validate_class_label(payload.get("class_label"))
    errors.extend(class_label_errors)

    errors.extend(validate_score_range(payload.get("total_score"), field_name="total_score"))

    best_resume_id_raw = payload.get("best_resume_id")
    errors.extend(validate_best_resume_id(best_resume_id_raw))
    best_resume_id = best_resume_id_raw.strip() if isinstance(best_resume_id_raw, str) else best_resume_id_raw

    errors.extend(
        validate_explanation_payload(
            payload.get("explanations"),
            class_label=normalized_label,
            field_name="explanations",
        )
    )

    errors.extend(
        validate_route_score_list(
            payload.get("route_scores"),
            best_resume_id=best_resume_id,
            field_name="route_scores",
        )
    )

    errors.extend(validate_red_flag_payload(payload.get("red_flags"), field_name="red_flags"))

    if normalized_label == "qualified" and best_resume_id is None:
        errors.append("best_resume_id: required when class_label is 'qualified'")

    red_flags = payload.get("red_flags")
    if normalized_label == "low_chance" and isinstance(red_flags, list) and len(red_flags) == 0:
        errors.append("red_flags: low_chance classification requires at least one red flag")

    return ScoringValidationResult(
        is_valid=not errors,
        errors=tuple(errors),
        normalized_label=normalized_label,
    )
