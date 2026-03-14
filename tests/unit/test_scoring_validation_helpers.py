"""Unit tests for scoring/classification validation helpers."""
from __future__ import annotations

from core.utils.validators.scoring_validators import (
    normalize_class_label,
    validate_best_resume_id,
    validate_class_label,
    validate_explanation_payload,
    validate_red_flag_payload,
    validate_resume_route_payload,
    validate_route_score_list,
    validate_score_range,
    validate_scoring_decision_payload,
)


def test_normalize_class_label_supports_aliases() -> None:
    assert normalize_class_label("Qualified") == "qualified"
    assert normalize_class_label("Low Chance") == "low_chance"
    assert normalize_class_label("low-chance") == "low_chance"


def test_validate_class_label_rejects_unknown_values() -> None:
    errors, normalized = validate_class_label("promising")
    assert errors
    assert normalized is None


def test_validate_score_range_enforces_bounds() -> None:
    assert not validate_score_range(0.5, field_name="total_score")
    assert validate_score_range(1.1, field_name="total_score")
    assert validate_score_range("high", field_name="total_score")


def test_validate_best_resume_id_format() -> None:
    assert not validate_best_resume_id("resume-ml")
    assert validate_best_resume_id(" ")
    assert validate_best_resume_id("***")


def test_validate_explanation_payload_is_scenario_sensitive() -> None:
    assert not validate_explanation_payload(
        ["Strong sponsor support", "Strong skill fit"],
        class_label="qualified",
    )
    errors = validate_explanation_payload(["Only one"], class_label="qualified")
    assert errors
    assert any("requires at least 2" in error for error in errors)


def test_validate_route_score_list_checks_structure() -> None:
    valid_routes = [
        {"resume_id": "resume-ml", "resume_variant": "ml", "score": 0.9, "active": True},
        {"resume_id": "resume-swe", "resume_variant": "swe", "score": 0.82, "active": True},
    ]
    invalid_routes = [
        {"resume_id": "resume-swe", "resume_variant": "swe", "score": 0.8, "active": False},
        {"resume_id": "resume-ml", "resume_variant": "ml", "score": 0.9, "active": True},
    ]

    assert not validate_route_score_list(valid_routes, best_resume_id="resume-ml")

    errors = validate_route_score_list(invalid_routes, best_resume_id="resume-swe")
    assert errors
    assert any("descending score" in error or "must reference an active" in error for error in errors)


def test_validate_red_flag_payload_structure() -> None:
    valid_flags = [{"code": "no_sponsorship", "severity": "high", "message": "Hard visa denial"}]
    invalid_flags = [{"code": "No Sponsorship", "severity": "critical", "message": ""}]

    assert not validate_red_flag_payload(valid_flags)

    errors = validate_red_flag_payload(invalid_flags)
    assert errors
    assert any("snake_case" in error for error in errors)
    assert any("severity" in error for error in errors)


def test_validate_scoring_decision_payload_cross_field_rules() -> None:
    valid_payload = {
        "schema_version": "1.0",
        "scoring_version": "0.1",
        "class_label": "low_chance",
        "total_score": 0.3,
        "best_resume_id": "resume-swe",
        "explanations": ["Eligibility gate blocks application."],
        "route_scores": [
            {"resume_id": "resume-swe", "resume_variant": "swe", "score": 0.7, "active": True}
        ],
        "red_flags": [
            {"code": "no_sponsorship", "severity": "high", "message": "No sponsorship available."}
        ],
    }
    invalid_payload = {
        "schema_version": "1.0",
        "scoring_version": "0.1",
        "class_label": "qualified",
        "total_score": 0.8,
        "best_resume_id": None,
        "explanations": ["Only one explanation"],
        "route_scores": [
            {"resume_id": "resume-swe", "resume_variant": "swe", "score": 0.7, "active": True}
        ],
        "red_flags": [],
    }

    assert validate_scoring_decision_payload(valid_payload).is_valid

    invalid_result = validate_scoring_decision_payload(invalid_payload)
    assert not invalid_result.is_valid
    assert any("best_resume_id" in error for error in invalid_result.errors)


def test_validate_resume_route_payload_contract() -> None:
    valid_payload = {
        "schema_version": "1.0",
        "scoring_version": "0.4",
        "job_id": "job-route-1",
        "user_id": "default",
        "best_resume_id": "resume-ml",
        "selected_resume_reason": "ML projects align best with required model training experience.",
        "route_scores": [
            {"resume_id": "resume-ml", "resume_variant": "ml", "score": 0.82, "active": True},
            {"resume_id": "resume-swe", "resume_variant": "swe", "score": 0.79, "active": True},
        ],
        "generated_at": "2026-03-13T12:00:00Z",
        "decision_label": "Stretch",
    }
    invalid_payload = {
        "schema_version": "one",
        "scoring_version": "0.4",
        "job_id": "   ",
        "best_resume_id": "resume-ml",
        "selected_resume_reason": "",
        "route_scores": [
            {"resume_id": "resume-ml", "resume_variant": "ml", "score": 0.82, "active": False},
            {"resume_id": "resume-swe", "resume_variant": "swe", "score": 0.79, "active": False},
        ],
        "generated_at": "not-a-time",
        "decision_label": "promising",
    }

    assert validate_resume_route_payload(valid_payload).is_valid
    invalid_result = validate_resume_route_payload(invalid_payload)
    assert not invalid_result.is_valid
    assert any("schema_version" in error for error in invalid_result.errors)
    assert any("job_id" in error for error in invalid_result.errors)
    assert any("selected_resume_reason" in error for error in invalid_result.errors)
    assert any("at least one active route" in error for error in invalid_result.errors)
