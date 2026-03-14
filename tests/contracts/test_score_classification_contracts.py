"""ScoreResult and classification/routing contract tests."""
from __future__ import annotations

import pytest

from core.utils.validators.contract_validators import validate_score_result
from core.utils.validators.scoring_validators import validate_scoring_decision_payload


def test_score_result_required_fields_and_range_sanity() -> None:
    valid_payload = {
        "job_id": "job-qa-score-1",
        "total_score": 0.77,
        "scoring_version": "0.1",
        "breakdown": {
            "sponsorship_score": 0.8,
            "skill_match_score": 0.75,
            "domain_match_score": 0.74,
            "level_match_score": 0.72,
            "recency_score": 0.8,
            "sponsorship_reason": "No explicit denial and supportive historical policy.",
            "skill_match_reason": "Resume aligns with required backend skills.",
        },
        "recommended_resume_id": "resume-swe",
        "recommended_resume_variant": "swe",
        "worth_applying": True,
        "priority": "high",
    }
    invalid_payload = {
        "job_id": "job-qa-score-2",
        "total_score": 1.4,
        "scoring_version": "bad-version",
        "breakdown": {
            "sponsorship_score": 0.8,
            "skill_match_score": 0.75,
            "domain_match_score": 0.74,
            "level_match_score": 0.72,
            "recency_score": 0.8,
        },
        "recommended_resume_id": "   ",
        "priority": "critical",
    }

    assert validate_score_result(valid_payload).is_valid

    invalid_result = validate_score_result(invalid_payload)
    assert not invalid_result.is_valid
    assert any("total_score" in error for error in invalid_result.errors)


def test_score_result_rejects_empty_explanation_when_provided() -> None:
    payload = {
        "job_id": "job-qa-score-3",
        "total_score": 0.72,
        "scoring_version": "0.1",
        "breakdown": {
            "sponsorship_score": 0.7,
            "skill_match_score": 0.72,
            "domain_match_score": 0.7,
            "level_match_score": 0.68,
            "recency_score": 0.8,
            "sponsorship_reason": "",
        },
        "priority": "normal",
    }

    result = validate_score_result(payload)
    assert not result.is_valid
    assert any("breakdown_explanations" in error for error in result.errors)


def test_class_label_and_route_shape_contract() -> None:
    valid_payload = {
        "schema_version": "1.0",
        "scoring_version": "0.1",
        "class_label": "Low Chance",
        "total_score": 0.31,
        "best_resume_id": "resume-swe",
        "explanations": ["Hard sponsor restriction present."],
        "route_scores": [
            {"resume_id": "resume-swe", "resume_variant": "swe", "score": 0.69, "active": True},
            {"resume_id": "resume-ml", "resume_variant": "ml", "score": 0.64, "active": True}
        ],
        "red_flags": [
            {"code": "no_sponsorship", "severity": "high", "message": "Will not sponsor visas."}
        ],
    }
    invalid_payload = {
        "schema_version": "1.0",
        "scoring_version": "0.1",
        "class_label": "qualified",
        "total_score": 0.8,
        "best_resume_id": None,
        "explanations": ["Only one reason"],
        "route_scores": [
            {"resume_id": "resume-swe", "resume_variant": "swe", "score": 0.8, "active": True}
        ],
        "red_flags": [],
    }

    assert validate_scoring_decision_payload(valid_payload).is_valid

    invalid_result = validate_scoring_decision_payload(invalid_payload)
    assert not invalid_result.is_valid
    assert any("best_resume_id" in error for error in invalid_result.errors)
    assert any("explanations" in error for error in invalid_result.errors)


@pytest.mark.skip(
    reason=(
        "waiting on shared contract freeze: ScoreResult does not yet own class_label, "
        "route_scores, or structured explanation objects"
    )
)
def test_placeholder_shared_score_result_includes_classification_fields() -> None:
    """Current assumption: classification/routing contract remains QA-layer, not shared schema."""
