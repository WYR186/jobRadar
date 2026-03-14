"""Validation helpers for sponsor/work-authorization detection artifacts.

These helpers are intentionally small and reusable by regression tests and
contract checks without owning shared schema definitions.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from core.rules import load_sponsor_rules_registry
from core.schemas.job import SponsorshipStatus

_SIGNAL_TYPE_SEPARATOR = re.compile(r"[\s\-]+")
_SIGNAL_TYPE_ALIASES = {
    "no_sponsorship": "visa_denial",
    "visa_sponsorship_denial": "visa_denial",
    "sponsorship_denied": "visa_denial",
    "work_authorization_generic": "authorization_generic",
    "itar_restriction": "export_control_signal",
    "ear_restriction": "export_control_signal",
}


@dataclass(frozen=True)
class SponsorDetectionValidationResult:
    """Validation result for sponsor-detection shaped payloads."""

    is_valid: bool
    errors: tuple[str, ...]
    normalized_signal_types: tuple[str, ...]


def allowed_sponsor_statuses() -> set[str]:
    return {status.value for status in SponsorshipStatus}


def known_signal_types() -> set[str]:
    registry = load_sponsor_rules_registry()
    return {
        rule.type
        for tier_rules in registry.categories.values()
        for rule in tier_rules
    }


def normalize_signal_type(signal_type: str) -> str:
    canonical = _SIGNAL_TYPE_SEPARATOR.sub("_", signal_type.strip().lower())
    return _SIGNAL_TYPE_ALIASES.get(canonical, canonical)


def validate_sponsor_status(value: Any, *, field_name: str = "sponsorship_status") -> list[str]:
    if not isinstance(value, str) or not value.strip():
        return [f"{field_name}: must be a non-empty string"]

    if value not in allowed_sponsor_statuses():
        allowed = ", ".join(sorted(allowed_sponsor_statuses()))
        return [f"{field_name}: unsupported value '{value}' (allowed: {allowed})"]
    return []


def validate_confidence_range(value: Any, *, field_name: str = "sponsorship_confidence") -> list[str]:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return [f"{field_name}: must be a float in [0.0, 1.0]"]

    if not 0.0 <= float(value) <= 1.0:
        return [f"{field_name}: must be between 0.0 and 1.0"]
    return []


def validate_signal_types(value: Any, *, field_name: str = "signal_types") -> tuple[list[str], tuple[str, ...]]:
    if value is None:
        return [], ()
    if not isinstance(value, list):
        return [f"{field_name}: must be a list of strings"], ()

    errors: list[str] = []
    normalized: list[str] = []
    allowed = known_signal_types()

    for index, raw in enumerate(value):
        if not isinstance(raw, str) or not raw.strip():
            errors.append(f"{field_name}[{index}]: must be a non-empty string")
            continue

        canonical = normalize_signal_type(raw)
        normalized.append(canonical)

        if canonical not in allowed:
            errors.append(f"{field_name}[{index}]: unknown signal type '{canonical}'")

    return errors, tuple(normalized)


def validate_evidence_spans(value: Any, *, field_name: str = "evidence_spans") -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list):
        return [f"{field_name}: must be a list"]

    errors: list[str] = []
    for index, span in enumerate(value):
        prefix = f"{field_name}[{index}]"

        if not isinstance(span, dict):
            errors.append(f"{prefix}: must be an object")
            continue

        for required_key in ("start", "end", "text", "signal_type"):
            if required_key not in span:
                errors.append(f"{prefix}.{required_key}: required")

        start = span.get("start")
        end = span.get("end")
        text = span.get("text")
        signal_type = span.get("signal_type")

        if not isinstance(start, int) or start < 0:
            errors.append(f"{prefix}.start: must be an integer >= 0")
        if not isinstance(end, int) or end <= 0:
            errors.append(f"{prefix}.end: must be a positive integer")
        if isinstance(start, int) and isinstance(end, int) and end <= start:
            errors.append(f"{prefix}.end: must be greater than start")

        if not isinstance(text, str) or not text.strip():
            errors.append(f"{prefix}.text: must be a non-empty string")

        if not isinstance(signal_type, str) or not signal_type.strip():
            errors.append(f"{prefix}.signal_type: must be a non-empty string")
        else:
            canonical = normalize_signal_type(signal_type)
            if canonical not in known_signal_types():
                errors.append(f"{prefix}.signal_type: unknown signal type '{canonical}'")

        if "confidence" in span:
            errors.extend(
                validate_confidence_range(
                    span.get("confidence"),
                    field_name=f"{prefix}.confidence",
                )
            )

        if "notes" in span and (not isinstance(span.get("notes"), str) or not span.get("notes").strip()):
            errors.append(f"{prefix}.notes: must be a non-empty string when provided")

    return errors


def validate_explanations(value: Any, *, field_name: str = "explanations") -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list):
        return [f"{field_name}: must be a list of non-empty strings"]

    errors: list[str] = []
    for index, entry in enumerate(value):
        if not isinstance(entry, str) or not entry.strip():
            errors.append(f"{field_name}[{index}]: must be a non-empty string")
    return errors


def validate_sponsor_detection_output(payload: dict[str, Any]) -> SponsorDetectionValidationResult:
    """Validate sponsor-detection shaped output and normalize signal types.

    Current assumptions (pending shared contract freeze):
    - `signal_types` and `evidence_spans` are optional, but validated when present.
    - `notes` and `explanations` are optional, but must be structured strings when present.
    """
    errors: list[str] = []

    errors.extend(validate_sponsor_status(payload.get("sponsorship_status")))
    errors.extend(validate_confidence_range(payload.get("sponsorship_confidence")))

    signal_errors, normalized_signal_types = validate_signal_types(payload.get("signal_types"))
    errors.extend(signal_errors)

    errors.extend(validate_evidence_spans(payload.get("evidence_spans")))
    errors.extend(validate_explanations(payload.get("explanations")))

    notes = payload.get("notes")
    if notes is not None and (not isinstance(notes, str) or not notes.strip()):
        errors.append("notes: must be a non-empty string when provided")

    return SponsorDetectionValidationResult(
        is_valid=not errors,
        errors=tuple(errors),
        normalized_signal_types=normalized_signal_types,
    )
