"""Regression checks for scoring fixture assets."""
from __future__ import annotations

import json
from pathlib import Path

from core.utils.validators.scoring_validators import (
    validate_best_resume_id,
    validate_class_label,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_PATH = REPO_ROOT / "fixtures" / "scoring_cases" / "scoring_regression_cases.json"

REQUIRED_FIELDS = {
    "fixture_id",
    "category",
    "job_snapshot",
    "resume_setup_summary",
    "expected_label",
    "expected_best_resume_type_or_id",
    "expected_top_reasons",
    "expected_red_flags",
    "notes",
}

REQUIRED_CATEGORIES = {
    "high_quality_qualified_job",
    "sponsor_unclear_stretch_job",
    "low_chance_no_sponsorship",
    "title_good_but_unrealistic_requirements",
    "high_tech_fit_high_sponsor_risk",
    "sponsor_ok_but_tech_mismatch",
    "systems_embedded_style_role",
    "ml_role_resume_swe_skew",
    "multiple_resumes_competing_best_route",
    "low_quality_recruiter_post",
}


def _load_cases() -> list[dict]:
    data = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    return data["cases"]


def test_scoring_regression_fixture_shape_and_label_sanity() -> None:
    for case in _load_cases():
        assert REQUIRED_FIELDS.issubset(case), case.get("fixture_id")

        label_errors, normalized_label = validate_class_label(case["expected_label"])
        assert not label_errors, (case["fixture_id"], label_errors)
        assert normalized_label is not None

        assert isinstance(case["job_snapshot"], dict), case["fixture_id"]
        assert isinstance(case["resume_setup_summary"], str) and case["resume_setup_summary"].strip(), case["fixture_id"]

        assert isinstance(case["expected_top_reasons"], list), case["fixture_id"]
        assert all(
            isinstance(reason, str) and reason.strip() for reason in case["expected_top_reasons"]
        ), case["fixture_id"]

        assert isinstance(case["expected_red_flags"], list), case["fixture_id"]


def test_scoring_regression_category_coverage() -> None:
    categories = {case["category"] for case in _load_cases()}
    assert REQUIRED_CATEGORIES.issubset(categories)


def test_best_resume_field_and_label_consistency() -> None:
    for case in _load_cases():
        best_resume = case["expected_best_resume_type_or_id"]
        label_errors, normalized_label = validate_class_label(case["expected_label"])
        assert not label_errors

        if best_resume == "none":
            assert normalized_label != "qualified", case["fixture_id"]
            continue

        id_errors = validate_best_resume_id(best_resume, field_name="expected_best_resume_type_or_id")
        assert not id_errors, (case["fixture_id"], id_errors)

        if normalized_label == "low_chance":
            assert case["expected_red_flags"], case["fixture_id"]
