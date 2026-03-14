"""Regression checks for extraction fixture assets."""
from __future__ import annotations

import json
from pathlib import Path

from core.schemas.job import JobLevel

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_PATH = REPO_ROOT / "fixtures" / "extraction_cases" / "extraction_regression_cases.json"

REQUIRED_FIELDS = {
    "fixture_id",
    "category",
    "raw_text",
    "expected_job_family",
    "expected_level",
    "expected_required_skills_subset",
    "expected_preferred_skills_subset",
    "expected_red_flags",
    "notes",
}

REQUIRED_CATEGORIES = {
    "swe_intern",
    "ml_intern",
    "data_role",
    "systems_embedded_role",
    "high_bar_experienced_role",
    "vague_low_quality_recruiter_post",
    "role_family_hard_to_infer",
    "preferred_vs_required_distinction",
    "strong_red_flag_case",
}

ALLOWED_JOB_FAMILIES = {"swe", "ml", "data", "systems", "unknown"}


def _load_cases() -> list[dict]:
    data = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    return data["cases"]


def test_extraction_fixture_shape_and_basic_values() -> None:
    allowed_levels = {level.value for level in JobLevel}

    for case in _load_cases():
        assert REQUIRED_FIELDS.issubset(case), case.get("fixture_id")
        assert case["expected_job_family"] in ALLOWED_JOB_FAMILIES, case["fixture_id"]
        assert case["expected_level"] in allowed_levels, case["fixture_id"]
        assert isinstance(case["expected_required_skills_subset"], list), case["fixture_id"]
        assert isinstance(case["expected_preferred_skills_subset"], list), case["fixture_id"]
        assert isinstance(case["expected_red_flags"], list), case["fixture_id"]
        assert case["raw_text"].strip(), case["fixture_id"]


def test_extraction_fixture_category_coverage() -> None:
    categories = {case["category"] for case in _load_cases()}
    assert REQUIRED_CATEGORIES.issubset(categories)


def test_required_and_preferred_skills_have_clean_strings() -> None:
    for case in _load_cases():
        for field in ("expected_required_skills_subset", "expected_preferred_skills_subset"):
            entries = case[field]
            assert all(isinstance(item, str) and item.strip() for item in entries), (
                case["fixture_id"],
                field,
            )


def test_preferred_vs_required_distinction_case_has_both_sets() -> None:
    target_cases = [
        case
        for case in _load_cases()
        if case["category"] == "preferred_vs_required_distinction"
    ]
    assert target_cases

    for case in target_cases:
        assert case["expected_required_skills_subset"], case["fixture_id"]
        assert case["expected_preferred_skills_subset"], case["fixture_id"]
