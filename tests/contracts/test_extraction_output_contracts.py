"""Extraction and sponsor-related output contract tests."""
from __future__ import annotations

import pytest

from core.utils.validators.contract_validators import (
    validate_extraction_result,
    validate_notification_payload,
)


def test_extraction_result_accepts_valid_sponsor_evidence_shape() -> None:
    payload = {
        "job_id": "job-qa-1",
        "sponsorship_status": "denied",
        "sponsorship_confidence": 0.94,
        "sponsorship_notes": "Clear denial statement in JD.",
        "extractor_version": "0.1",
        "extraction_method": "rule_based",
        "raw_signals": {
            "matched_signal_types": ["visa_denial"],
            "evidence_spans": [
                {
                    "start": 8,
                    "end": 33,
                    "text": "no visa sponsorship offered",
                    "signal_type": "visa_denial",
                    "confidence": 0.94,
                    "notes": "explicit denial phrase",
                }
            ],
            "explanations": ["Hard denial language detected."],
        },
    }

    result = validate_extraction_result(payload)
    assert result.is_valid, result.errors


def test_extraction_result_rejects_invalid_evidence_spans() -> None:
    payload = {
        "job_id": "job-qa-2",
        "sponsorship_status": "unknown",
        "sponsorship_confidence": 0.41,
        "extractor_version": "0.1",
        "extraction_method": "hybrid",
        "raw_signals": {
            "matched_signal_types": ["authorization_generic"],
            "evidence_spans": [
                {
                    "start": 40,
                    "end": 12,
                    "text": "broken span",
                    "signal_type": "authorization_generic",
                }
            ],
        },
    }

    result = validate_extraction_result(payload)
    assert not result.is_valid
    assert any("evidence_spans[0].end" in error for error in result.errors)


def test_extraction_result_rejects_invalid_explanation_shape() -> None:
    payload = {
        "job_id": "job-qa-3",
        "sponsorship_status": "unknown",
        "sponsorship_confidence": 0.5,
        "extractor_version": "0.1",
        "extraction_method": "rule_based",
        "raw_signals": {
            "matched_signal_types": ["policy_variability"],
            "explanations": ["", 123],
        },
    }

    result = validate_extraction_result(payload)
    assert not result.is_valid
    assert any("explanations" in error for error in result.errors)


def test_notification_payload_checks_reason_structure() -> None:
    valid_payload = {
        "job_id": "job-1",
        "title": "SWE Intern",
        "company": "Acme",
        "sponsorship_status": "confirmed",
        "total_score": 0.91,
        "channel": "slack",
        "key_reasons": ["Strong skills match", "Sponsor support is available"],
        "recommended_resume": "ml",
    }
    invalid_payload = {
        "job_id": "job-1",
        "title": "SWE Intern",
        "company": "Acme",
        "sponsorship_status": "confirmed",
        "total_score": 0.91,
        "channel": "slack",
        "key_reasons": [""],
        "recommended_resume": "   ",
    }

    assert validate_notification_payload(valid_payload).is_valid

    invalid_result = validate_notification_payload(invalid_payload)
    assert not invalid_result.is_valid
    assert any("key_reasons" in error for error in invalid_result.errors)
    assert any("recommended_resume" in error for error in invalid_result.errors)


@pytest.mark.skip(
    reason=(
        "waiting on shared contract freeze: evidence provenance fields "
        "(document_id/source_block_id) are not in shared ExtractionResult contract yet"
    )
)
def test_placeholder_requires_evidence_provenance_fields() -> None:
    """Current assumption: evidence spans are optional and may not include provenance IDs."""


@pytest.mark.skip(
    reason=(
        "waiting on shared contract freeze: explanation object shape "
        "(rationale_type/confidence attribution) has not been finalized"
    )
)
def test_placeholder_requires_structured_explanations() -> None:
    """Current assumption: explanations are optional free-text strings in raw_signals."""
