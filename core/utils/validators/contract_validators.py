"""Contract validators around frozen schema models.

These helpers are designed for tests and fixture checks. They do not mutate
shared schema definitions.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Callable, Iterable

from pydantic import BaseModel, ValidationError

from core.schemas.job import (
    CanonicalJob,
    ExtractionResult,
    JobType,
    SCHEMA_VERSION as JOB_SCHEMA_VERSION,
    SponsorshipStatus,
)
from core.schemas.notification import (
    NotificationPayload,
)
from core.schemas.resume import ResumeFeatureSet, SCHEMA_VERSION as RESUME_SCHEMA_VERSION
from core.schemas.scoring import ScoreResult
from core.schemas.user import (
    FeedbackEvent,
    SCHEMA_VERSION as USER_SCHEMA_VERSION,
    UserPreferences,
)
from core.utils.validators.scoring_validators import (
    validate_best_resume_id,
    validate_score_range,
)
from core.utils.validators.sponsor_validators import validate_sponsor_detection_output

_VERSION_PATTERN = re.compile(r"^\d+\.\d+(?:\.\d+)?$")
_ALLOWED_EXTRACTION_METHODS = {"rule_based", "llm", "hybrid"}
_ALLOWED_RESUME_VARIANTS = {"swe", "ml", "data", "systems"}
_ALLOWED_PRIORITIES = {"high", "normal", "low"}
_ALLOWED_NOTIFICATION_CHANNELS = {"console", "slack", "email"}
_ALLOWED_NOTIFICATION_MODES = {"realtime", "digest", "dashboard_only"}
_ALLOWED_NOTIFICATION_CLASSIFICATIONS = {"Qualified", "Stretch", "Low Chance", "Blocked", "Unknown"}
_ALLOWED_VISA_STATUSES = {"F1-OPT", "H1B", "GC", "USC"}
_ALLOWED_FEEDBACK_ACTIONS = {"applied", "skipped", "saved", "archived", "flagged"}
_ALLOWED_SPONSORSHIP_STATUSES = {status.value for status in SponsorshipStatus}
_ALLOWED_JOB_TYPES = {job_type.value for job_type in JobType}
_EXTRACTION_SCHEMA_VERSION = str(ExtractionResult.model_fields["schema_version"].default)
_SCORING_SCHEMA_VERSION = str(ScoreResult.model_fields["schema_version"].default)
_NOTIFICATION_SCHEMA_VERSION = str(NotificationPayload.model_fields["schema_version"].default)
_URL_PATTERN = re.compile(r"^https?://", re.IGNORECASE)
_CONTENT_HASH_PATTERN = re.compile(r"^[a-fA-F0-9]{64}$")


@dataclass(frozen=True)
class ContractValidationResult:
    """Validation result returned by contract validator helpers."""

    is_valid: bool
    errors: tuple[str, ...]
    normalized_payload: dict[str, Any] | None = None


def _format_pydantic_errors(exc: ValidationError) -> list[str]:
    errors: list[str] = []
    for issue in exc.errors():
        path = ".".join(str(part) for part in issue.get("loc", ())) or "<root>"
        errors.append(f"{path}: {issue.get('msg', 'invalid value')}")
    return errors


def _with_default_schema_version(payload: dict[str, Any], default_version: str) -> dict[str, Any]:
    """Compatibility helper for payloads produced before explicit schema_version injection."""
    normalized = dict(payload)
    normalized.setdefault("schema_version", default_version)
    return normalized


def _check_allowed_value(field: str, value: str | None, allowed: set[str]) -> list[str]:
    if value is None:
        return []
    if value not in allowed:
        allowed_values = ", ".join(sorted(allowed))
        return [f"{field}: unsupported enum value '{value}' (allowed: {allowed_values})"]
    return []


def _check_allowed_values(field: str, values: Iterable[str], allowed: set[str]) -> list[str]:
    errors: list[str] = []
    for value in values:
        errors.extend(_check_allowed_value(field, value, allowed))
    return errors


def _check_version_field(field: str, value: str) -> list[str]:
    if not _VERSION_PATTERN.match(value):
        return [f"{field}: invalid version string '{value}'"]
    return []


def _coerce_extraction_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Compatibility helper for ExtractionResult schema evolution.

    Supports legacy fixtures that only provide sponsorship_* fields and
    raw_signals.evidence_spans with start/end offsets.
    """
    normalized = dict(payload)
    normalized.setdefault("schema_version", _EXTRACTION_SCHEMA_VERSION)

    if "sponsor" not in normalized:
        status = normalized.get("sponsorship_status", "unknown")
        confidence = normalized.get("sponsorship_confidence", 0.0)
        decision_map = {
            "confirmed": "yes",
            "likely": "yes",
            "denied": "no",
            "unknown": "unclear",
            "unlikely": "unclear",
        }
        normalized["sponsor"] = {
            "decision": decision_map.get(str(status), "unclear"),
            "confidence": float(confidence) if isinstance(confidence, (int, float)) else 0.0,
            "signals": normalized.get("work_auth_signals", []),
            "deny_signals": [],
            "confirm_signals": [],
            "clearance_signals": [],
            "notes": normalized.get("sponsorship_notes"),
        }

    raw_signals = normalized.get("raw_signals")
    if isinstance(raw_signals, dict):
        if not normalized.get("signal_types") and isinstance(raw_signals.get("matched_signal_types"), list):
            normalized["signal_types"] = raw_signals["matched_signal_types"]

        if not normalized.get("evidence_spans") and isinstance(raw_signals.get("evidence_spans"), list):
            converted: list[dict[str, Any]] = []
            for span in raw_signals["evidence_spans"]:
                if not isinstance(span, dict):
                    continue
                converted.append(
                    {
                        "text": span.get("text", ""),
                        "section": span.get("section", "work_auth"),
                        "signal_type": span.get("signal_type", "unknown"),
                        "confidence": span.get(
                            "confidence",
                            normalized.get("sponsorship_confidence", 0.0),
                        ),
                        "start_char": span.get("start_char", span.get("start")),
                        "end_char": span.get("end_char", span.get("end")),
                    }
                )
            normalized["evidence_spans"] = converted

    return normalized


def _classification_from_score(total_score: float) -> str:
    if total_score >= 0.75:
        return "Qualified"
    if total_score >= 0.45:
        return "Stretch"
    return "Low Chance"


def _coerce_score_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Compatibility helper for ScoringResult schema evolution."""
    normalized = dict(payload)
    # Shared scoring schema is currently v2.x; coerce legacy fixtures to current contract.
    normalized["schema_version"] = _SCORING_SCHEMA_VERSION
    normalized.setdefault(
        "scoring_version",
        str(ScoreResult.model_fields["scoring_version"].default),
    )
    normalized.setdefault(
        "classifier_version",
        str(ScoreResult.model_fields["classifier_version"].default),
    )

    total_score = normalized.get("total_score")
    overall_score = normalized.get("overall_score")
    if overall_score is None and isinstance(total_score, (int, float)):
        overall_score = float(total_score)
        normalized["overall_score"] = overall_score
    elif isinstance(overall_score, (int, float)):
        overall_score = float(overall_score)
    else:
        overall_score = 0.0
        normalized.setdefault("overall_score", 0.0)

    normalized.setdefault("total_score", overall_score)

    classification = normalized.get("classification")
    if classification is None and isinstance(overall_score, (int, float)):
        normalized["classification"] = _classification_from_score(float(overall_score))

    breakdown = normalized.get("breakdown", {})
    sponsorship_score = 0.0
    skill_score = 0.0
    domain_score = 0.0
    recency_score = 0.0
    if isinstance(breakdown, dict):
        sponsorship_score = float(breakdown.get("sponsorship_score", 0.0))
        skill_score = float(breakdown.get("skill_match_score", 0.0))
        domain_score = float(breakdown.get("domain_match_score", 0.0))
        recency_score = float(breakdown.get("recency_score", 0.0))

    normalized.setdefault(
        "eligibility",
        {
            "score": sponsorship_score,
            "sponsor_fit": sponsorship_score,
            "level_fit": float(breakdown.get("level_match_score", 0.0))
            if isinstance(breakdown, dict)
            else 0.0,
            "experience_fit": 0.0,
            "education_fit": 0.0,
            "sponsor_reason": breakdown.get("sponsorship_reason")
            if isinstance(breakdown, dict)
            else None,
            "level_reason": None,
            "experience_reason": None,
            "is_hard_blocked": normalized.get("worth_applying") is False
            and (normalized.get("classification") in {"Low Chance", "Blocked"}),
            "hard_block_reason": None,
        },
    )
    normalized.setdefault(
        "tech_fit",
        {
            "score": skill_score,
            "required_skills_coverage": skill_score,
            "preferred_skills_overlap": 0.0,
            "domain_alignment": domain_score,
            "matched_required": [],
            "missed_required": [],
            "matched_preferred": [],
            "matched_domains": [],
        },
    )
    normalized.setdefault(
        "project_relevance",
        {
            "score": domain_score,
            "job_family_match": domain_score,
            "domain_overlap": domain_score,
            "variant_alignment": domain_score,
            "reason": breakdown.get("recommended_resume_reason")
            if isinstance(breakdown, dict)
            else None,
        },
    )
    normalized.setdefault(
        "risk",
        {
            "penalty": max(0.0, min(1.0, 1.0 - recency_score)),
            "sponsor_unclear": False,
            "low_quality_post": False,
            "has_red_flags": False,
            "severe_mismatch": False,
            "reasons": [],
        },
    )

    recommended_resume_id = normalized.get("recommended_resume_id")
    recommended_resume_variant = normalized.get("recommended_resume_variant")
    if "best_resume_id" not in normalized and recommended_resume_id is not None:
        normalized["best_resume_id"] = recommended_resume_id
    if "best_resume_variant" not in normalized and recommended_resume_variant is not None:
        normalized["best_resume_variant"] = recommended_resume_variant

    if "resume_routes" not in normalized and normalized.get("best_resume_id") is not None:
        route_score = max(0.0, min(1.0, float(overall_score)))
        normalized["resume_routes"] = [
            {
                "resume_id": normalized["best_resume_id"],
                "resume_variant": normalized.get("best_resume_variant") or "swe",
                "overall_route_score": route_score,
                "tech_fit": normalized.get("tech_fit"),
                "project_relevance": normalized.get("project_relevance"),
                "reasoning": (
                    breakdown.get("recommended_resume_reason")
                    if isinstance(breakdown, dict)
                    else ""
                )
                or "",
            }
        ]
    normalized.setdefault("resume_routes", [])

    if "explanation" not in normalized:
        reasons: list[str] = []
        if isinstance(breakdown, dict):
            for field in ("sponsorship_reason", "skill_match_reason", "recommended_resume_reason"):
                value = breakdown.get(field)
                if isinstance(value, str) and value.strip():
                    reasons.append(value.strip())
        if not reasons:
            reasons = ["Scoring generated by compatibility layer."]

        classification_value = normalized.get("classification", "Stretch")
        normalized["explanation"] = {
            "classification": classification_value,
            "classification_reason": reasons[0],
            "sponsor_verdict": "Unknown — check manually",
            "sponsor_confidence_pct": int(max(0, min(100, sponsorship_score * 100))),
            "sponsor_notes": breakdown.get("sponsorship_reason")
            if isinstance(breakdown, dict)
            else None,
            "top_reasons": reasons,
            "missing_skills": [],
            "weak_areas": [],
            "red_flags": [],
            "best_resume_variant": normalized.get("best_resume_variant"),
            "best_resume_reason": (
                breakdown.get("recommended_resume_reason")
                if isinstance(breakdown, dict)
                else ""
            )
            or "",
            "caution_notes": [],
        }

    return normalized


def _coerce_notification_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Compatibility helper for NotificationPayload schema evolution."""
    normalized = dict(payload)
    normalized["schema_version"] = _NOTIFICATION_SCHEMA_VERSION
    normalized.setdefault("mode", "realtime")
    normalized.setdefault("classification", "Unknown")
    normalized.setdefault("sponsor_verdict", "")
    normalized.setdefault("red_flags", [])
    normalized.setdefault("caution_notes", [])
    return normalized


def _validate_model(
    model_cls: type[BaseModel],
    payload: dict[str, Any],
    *,
    expected_schema_version: str,
    extra_checks: tuple[Callable[[BaseModel], list[str]], ...] = (),
) -> ContractValidationResult:
    normalized_payload = _with_default_schema_version(payload, expected_schema_version)

    try:
        model = model_cls.model_validate(normalized_payload)
    except ValidationError as exc:
        return ContractValidationResult(is_valid=False, errors=tuple(_format_pydantic_errors(exc)))

    errors: list[str] = []
    schema_version = getattr(model, "schema_version", None)
    if schema_version != expected_schema_version:
        errors.append(
            f"schema_version: expected '{expected_schema_version}', got '{schema_version}'"
        )

    for check in extra_checks:
        errors.extend(check(model))

    return ContractValidationResult(
        is_valid=not errors,
        errors=tuple(errors),
        normalized_payload=model.model_dump(mode="python"),
    )


def _check_extraction_result(model: BaseModel) -> list[str]:
    extraction_result = ExtractionResult.model_validate(model.model_dump(mode="python"))
    errors: list[str] = []
    errors.extend(_check_version_field("extractor_version", extraction_result.extractor_version))
    errors.extend(_check_version_field("pipeline_version", extraction_result.pipeline_version))
    errors.extend(
        _check_allowed_value(
            "extraction_method",
            extraction_result.extraction_method,
            _ALLOWED_EXTRACTION_METHODS,
        )
    )

    raw_signals = extraction_result.raw_signals if isinstance(extraction_result.raw_signals, dict) else {}
    evidence_spans = [
        {
            "start": span.start_char,
            "end": span.end_char,
            "text": span.text,
            "signal_type": span.signal_type,
            "confidence": span.confidence,
        }
        for span in extraction_result.evidence_spans
    ]
    sponsor_validation = validate_sponsor_detection_output(
        {
            "sponsorship_status": extraction_result.sponsorship_status.value,
            "sponsorship_confidence": extraction_result.sponsorship_confidence,
            "signal_types": extraction_result.signal_types or raw_signals.get("matched_signal_types"),
            "evidence_spans": evidence_spans,
            "explanations": raw_signals.get("explanations") or extraction_result.realism_notes,
            "notes": extraction_result.sponsorship_notes or extraction_result.sponsor.notes,
        }
    )
    errors.extend(sponsor_validation.errors)

    return errors


def _check_canonical_job(model: BaseModel) -> list[str]:
    canonical_job = CanonicalJob.model_validate(model.model_dump(mode="python"))
    errors: list[str] = []

    for field_name in ("source", "title", "company"):
        value = getattr(canonical_job, field_name)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field_name}: must be a non-empty string")

    if canonical_job.source_url is not None and not _URL_PATTERN.match(canonical_job.source_url):
        errors.append("source_url: must start with http:// or https:// when provided")
    if canonical_job.apply_url is not None and not _URL_PATTERN.match(canonical_job.apply_url):
        errors.append("apply_url: must start with http:// or https:// when provided")

    if canonical_job.content_hash is not None and not _CONTENT_HASH_PATTERN.match(canonical_job.content_hash):
        errors.append("content_hash: must be a 64-character hex digest when provided")

    if canonical_job.posted_at is not None and canonical_job.expires_at is not None:
        if canonical_job.expires_at < canonical_job.posted_at:
            errors.append("expires_at: must be greater than or equal to posted_at")
    if canonical_job.updated_at < canonical_job.created_at:
        errors.append("updated_at: must be greater than or equal to created_at")

    if canonical_job.sponsorship_notes is not None and not canonical_job.sponsorship_notes.strip():
        errors.append("sponsorship_notes: must be non-empty when provided")

    if canonical_job.normalized_description is not None and not canonical_job.normalized_description.strip():
        errors.append("normalized_description: must be non-empty when provided")

    for list_field in ("tech_stack", "domains", "teams"):
        values = getattr(canonical_job, list_field)
        for index, value in enumerate(values):
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{list_field}[{index}]: must be a non-empty string")

    return errors


def _check_resume_feature_set(model: BaseModel) -> list[str]:
    feature_set = ResumeFeatureSet.model_validate(model.model_dump(mode="python"))
    errors: list[str] = []
    errors.extend(_check_version_field("feature_version", feature_set.feature_version))
    errors.extend(_check_allowed_value("variant", feature_set.variant, _ALLOWED_RESUME_VARIANTS))
    return errors


def _check_score_result(model: BaseModel) -> list[str]:
    score_result = ScoreResult.model_validate(model.model_dump(mode="python"))
    errors: list[str] = []
    errors.extend(_check_version_field("scoring_version", score_result.scoring_version))
    errors.extend(_check_version_field("classifier_version", score_result.classifier_version))
    errors.extend(_check_allowed_value("priority", score_result.priority, _ALLOWED_PRIORITIES))

    errors.extend(
        validate_best_resume_id(
            score_result.best_resume_id,
            field_name="best_resume_id",
        )
    )
    if (
        score_result.best_resume_variant is not None
        and score_result.best_resume_variant not in _ALLOWED_RESUME_VARIANTS
    ):
        allowed_variants = ", ".join(sorted(_ALLOWED_RESUME_VARIANTS))
        errors.append(
            "best_resume_variant: "
            f"unsupported enum value '{score_result.best_resume_variant}' "
            f"(allowed: {allowed_variants})"
        )

    errors.extend(validate_score_range(score_result.overall_score, field_name="overall_score"))
    errors.extend(validate_score_range(score_result.total_score, field_name="total_score"))

    if score_result.best_resume_id is not None and score_result.resume_routes:
        route_ids = {route.resume_id for route in score_result.resume_routes}
        if score_result.best_resume_id not in route_ids:
            errors.append("resume_routes: best_resume_id not found in route list")

    explanations = [
        score_result.explanation.classification_reason,
        *score_result.explanation.top_reasons,
    ]
    for index, reason in enumerate(explanations):
        if reason is not None and not reason.strip():
            errors.append(f"explanation_items[{index}]: must be non-empty when provided")

    if (
        score_result.explanation.sponsor_notes is not None
        and not score_result.explanation.sponsor_notes.strip()
    ):
        errors.append("breakdown_explanations[0]: must be non-empty when provided")

    # Require at least one non-empty reason when recommending a job.
    if score_result.worth_applying and not any(
        isinstance(entry, str) and entry.strip() for entry in explanations
    ):
        errors.append(
            "explanation: worth_applying=true requires at least one non-empty explanation reason"
        )
    return errors


def _check_notification_payload(model: BaseModel) -> list[str]:
    payload = NotificationPayload.model_validate(model.model_dump(mode="python"))
    errors: list[str] = []
    errors.extend(_check_allowed_value("channel", payload.channel, _ALLOWED_NOTIFICATION_CHANNELS))
    errors.extend(_check_allowed_value("mode", payload.mode, _ALLOWED_NOTIFICATION_MODES))
    errors.extend(
        _check_allowed_value(
            "classification",
            payload.classification,
            _ALLOWED_NOTIFICATION_CLASSIFICATIONS,
        )
    )
    errors.extend(
        _check_allowed_value(
            "sponsorship_status",
            payload.sponsorship_status,
            _ALLOWED_SPONSORSHIP_STATUSES,
        )
    )
    errors.extend(validate_score_range(payload.total_score, field_name="total_score"))

    if payload.notification_id is not None and not payload.notification_id.strip():
        errors.append("notification_id: must be a non-empty string when provided")

    for index, reason in enumerate(payload.key_reasons):
        if not isinstance(reason, str) or not reason.strip():
            errors.append(f"key_reasons[{index}]: must be a non-empty string")
    for index, flag in enumerate(payload.red_flags):
        if not isinstance(flag, str) or not flag.strip():
            errors.append(f"red_flags[{index}]: must be a non-empty string")
    for index, note in enumerate(payload.caution_notes):
        if not isinstance(note, str) or not note.strip():
            errors.append(f"caution_notes[{index}]: must be a non-empty string")

    if payload.recommended_resume is not None and not payload.recommended_resume.strip():
        errors.append("recommended_resume: must be a non-empty string when provided")
    if payload.sponsor_verdict and not payload.sponsor_verdict.strip():
        errors.append("sponsor_verdict: must be non-empty when provided")

    if payload.sent_at is not None and payload.sent_at < payload.created_at:
        errors.append("sent_at: must be greater than or equal to created_at")
    return errors


def _check_user_preferences(model: BaseModel) -> list[str]:
    preferences = UserPreferences.model_validate(model.model_dump(mode="python"))
    errors: list[str] = []
    errors.extend(_check_allowed_value("visa_status", preferences.visa_status, _ALLOWED_VISA_STATUSES))
    errors.extend(
        _check_allowed_values("target_job_types", preferences.target_job_types, _ALLOWED_JOB_TYPES)
    )
    errors.extend(
        _check_allowed_values(
            "notification_channels",
            preferences.notification_channels,
            _ALLOWED_NOTIFICATION_CHANNELS,
        )
    )

    if not 0.0 <= preferences.min_score_threshold <= 1.0:
        errors.append("min_score_threshold: must be between 0.0 and 1.0")
    if not 0.0 <= preferences.notify_above_score <= 1.0:
        errors.append("notify_above_score: must be between 0.0 and 1.0")

    return errors


def _check_feedback_event(model: BaseModel) -> list[str]:
    feedback_event = FeedbackEvent.model_validate(model.model_dump(mode="python"))
    errors: list[str] = []
    if not feedback_event.job_id.strip():
        errors.append("job_id: must be a non-empty string")
    if not feedback_event.user_id.strip():
        errors.append("user_id: must be a non-empty string")
    if not feedback_event.action.strip():
        errors.append("action: must be a non-empty string")

    errors.extend(_check_allowed_value("action", feedback_event.action, _ALLOWED_FEEDBACK_ACTIONS))
    if feedback_event.event_id is not None and not feedback_event.event_id.strip():
        errors.append("event_id: must be a non-empty string when provided")
    if feedback_event.resume_used is not None and not feedback_event.resume_used.strip():
        errors.append("resume_used: must be a non-empty string when provided")
    if feedback_event.notes is not None and not feedback_event.notes.strip():
        errors.append("notes: must be a non-empty string when provided")
    return errors


def validate_canonical_job(payload: dict[str, Any]) -> ContractValidationResult:
    """Validate CanonicalJob payload and schema version."""
    return _validate_model(
        CanonicalJob,
        payload,
        expected_schema_version=JOB_SCHEMA_VERSION,
        extra_checks=(_check_canonical_job,),
    )


def validate_extraction_result(payload: dict[str, Any]) -> ContractValidationResult:
    """Validate ExtractionResult contract including enum and version checks."""
    normalized_payload = _coerce_extraction_payload(payload)
    return _validate_model(
        ExtractionResult,
        normalized_payload,
        expected_schema_version=_EXTRACTION_SCHEMA_VERSION,
        extra_checks=(_check_extraction_result,),
    )


def validate_resume_feature_set(payload: dict[str, Any]) -> ContractValidationResult:
    """Validate ResumeFeatureSet contract including variant sanity checks."""
    return _validate_model(
        ResumeFeatureSet,
        payload,
        expected_schema_version=RESUME_SCHEMA_VERSION,
        extra_checks=(_check_resume_feature_set,),
    )


def validate_score_result(payload: dict[str, Any]) -> ContractValidationResult:
    """Validate ScoreResult contract including priority enum checks."""
    normalized_payload = _coerce_score_payload(payload)
    return _validate_model(
        ScoreResult,
        normalized_payload,
        expected_schema_version=_SCORING_SCHEMA_VERSION,
        extra_checks=(_check_score_result,),
    )


def validate_notification_payload(payload: dict[str, Any]) -> ContractValidationResult:
    """Validate NotificationPayload contract and known channel/status values."""
    normalized_payload = _coerce_notification_payload(payload)
    return _validate_model(
        NotificationPayload,
        normalized_payload,
        expected_schema_version=_NOTIFICATION_SCHEMA_VERSION,
        extra_checks=(_check_notification_payload,),
    )


def validate_user_preferences(payload: dict[str, Any]) -> ContractValidationResult:
    """Validate UserPreferences contract and bounded score thresholds."""
    return _validate_model(
        UserPreferences,
        payload,
        expected_schema_version=USER_SCHEMA_VERSION,
        extra_checks=(_check_user_preferences,),
    )


def validate_feedback_event(payload: dict[str, Any]) -> ContractValidationResult:
    """Validate FeedbackEvent contract and action enum values."""
    return _validate_model(
        FeedbackEvent,
        payload,
        expected_schema_version=USER_SCHEMA_VERSION,
        extra_checks=(_check_feedback_event,),
    )
