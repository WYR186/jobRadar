"""Regression checks for resume routing validation fixtures."""
from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_PATH = REPO_ROOT / "fixtures" / "scoring_cases" / "resume_routing_validation_cases.json"

REQUIRED_FIELDS = {
    "fixture_id",
    "category",
    "job_snapshot",
    "route_candidates",
    "expected_best_resume_id",
    "expected_rank_order",
    "notes",
}

REQUIRED_CATEGORIES = {
    "swe_vs_ml_resume",
    "ml_vs_data_resume",
    "systems_vs_swe_resume",
    "active_inactive_resume_behavior",
    "no_clearly_good_resume_case",
    "two_resumes_close_call",
}



def _load_cases() -> list[dict]:
    data = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    return data["cases"]


def test_routing_fixture_shape_and_candidate_fields() -> None:
    for case in _load_cases():
        assert REQUIRED_FIELDS.issubset(case), case.get("fixture_id")
        assert isinstance(case["job_snapshot"], str) and case["job_snapshot"].strip(), case["fixture_id"]

        candidates = case["route_candidates"]
        assert isinstance(candidates, list) and len(candidates) >= 2, case["fixture_id"]

        candidate_ids: list[str] = []
        for idx, candidate in enumerate(candidates):
            assert isinstance(candidate, dict), (case["fixture_id"], idx)
            for field in ("resume_id", "resume_variant", "active", "fit_signal"):
                assert field in candidate, (case["fixture_id"], idx, field)

            assert isinstance(candidate["resume_id"], str) and candidate["resume_id"].strip(), case["fixture_id"]
            assert isinstance(candidate["resume_variant"], str) and candidate["resume_variant"].strip(), case["fixture_id"]
            assert isinstance(candidate["active"], bool), case["fixture_id"]
            assert candidate["fit_signal"] in {"high", "medium", "low"}, case["fixture_id"]
            candidate_ids.append(candidate["resume_id"])

        rank_order = case["expected_rank_order"]
        assert isinstance(rank_order, list) and rank_order, case["fixture_id"]
        assert all(isinstance(item, str) and item.strip() for item in rank_order), case["fixture_id"]
        assert set(rank_order).issubset(set(candidate_ids)), case["fixture_id"]

        best_resume = case["expected_best_resume_id"]
        if best_resume is not None:
            assert best_resume in candidate_ids, case["fixture_id"]


def test_routing_category_coverage() -> None:
    categories = {case["category"] for case in _load_cases()}
    assert REQUIRED_CATEGORIES.issubset(categories)


def test_no_clearly_good_case_allows_null_best_resume() -> None:
    target_cases = [
        case
        for case in _load_cases()
        if case["category"] == "no_clearly_good_resume_case"
    ]
    assert target_cases
    for case in target_cases:
        assert case["expected_best_resume_id"] is None


def test_active_inactive_case_does_not_select_inactive_best() -> None:
    target_cases = [
        case
        for case in _load_cases()
        if case["category"] == "active_inactive_resume_behavior"
    ]
    assert target_cases

    for case in target_cases:
        by_id = {candidate["resume_id"]: candidate for candidate in case["route_candidates"]}
        best = case["expected_best_resume_id"]
        assert best is not None
        assert by_id[best]["active"], case["fixture_id"]
