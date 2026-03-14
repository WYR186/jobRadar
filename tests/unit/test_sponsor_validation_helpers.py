"""Unit tests for sponsor-detection validation helpers."""
from __future__ import annotations

from core.utils.validators.sponsor_validators import (
    normalize_signal_type,
    validate_confidence_range,
    validate_evidence_spans,
    validate_signal_types,
    validate_sponsor_detection_output,
    validate_sponsor_status,
)


def test_normalize_signal_type_applies_aliases() -> None:
    assert normalize_signal_type("NO-SPONSORSHIP") == "visa_denial"
    assert normalize_signal_type("authorization generic") == "authorization_generic"


def test_validate_sponsor_status_rejects_unknown_values() -> None:
    assert not validate_sponsor_status("confirmed")
    errors = validate_sponsor_status("possible")
    assert errors
    assert "unsupported value" in errors[0]


def test_validate_confidence_range_enforces_bounds() -> None:
    assert not validate_confidence_range(0.5)
    assert validate_confidence_range(1.1)
    assert validate_confidence_range("high")


def test_validate_signal_types_normalizes_known_values() -> None:
    errors, normalized = validate_signal_types(["authorization generic", "visa_denial"])
    assert not errors
    assert normalized == ("authorization_generic", "visa_denial")


def test_validate_evidence_spans_catches_shape_issues() -> None:
    valid_spans = [
        {
            "start": 0,
            "end": 22,
            "text": "no visa sponsorship",
            "signal_type": "visa_denial",
            "confidence": 0.92,
            "notes": "clear denial phrase",
        }
    ]
    invalid_spans = [
        {
            "start": 10,
            "end": 3,
            "text": "bad",
            "signal_type": "visa_denial",
        }
    ]

    assert not validate_evidence_spans(valid_spans)
    errors = validate_evidence_spans(invalid_spans)
    assert errors
    assert any("must be greater than start" in error for error in errors)


def test_validate_sponsor_detection_output_validates_full_shape() -> None:
    valid_payload = {
        "sponsorship_status": "unknown",
        "sponsorship_confidence": 0.51,
        "signal_types": ["authorization_generic"],
        "evidence_spans": [
            {
                "start": 2,
                "end": 28,
                "text": "eligible to work in the U.S.",
                "signal_type": "authorization_generic",
                "confidence": 0.51,
            }
        ],
        "explanations": ["Authorization language present without policy statement."],
        "notes": "Needs manual review.",
    }
    invalid_payload = {
        "sponsorship_status": "possible",
        "sponsorship_confidence": -0.1,
        "signal_types": ["nonexistent_type"],
        "evidence_spans": [
            {
                "start": -1,
                "end": 0,
                "text": "",
                "signal_type": "nonexistent_type",
            }
        ],
        "explanations": ["", 123],
        "notes": "",
    }

    valid_result = validate_sponsor_detection_output(valid_payload)
    assert valid_result.is_valid, valid_result.errors

    invalid_result = validate_sponsor_detection_output(invalid_payload)
    assert not invalid_result.is_valid
    assert len(invalid_result.errors) >= 5
