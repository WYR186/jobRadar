"""Regression checks for export/archive and readiness fixture quality."""
from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
EXPORT_FIXTURES = REPO_ROOT / "fixtures" / "export_cases" / "export_archive_contract_cases.json"
OWNERSHIP_FIXTURES = REPO_ROOT / "fixtures" / "export_cases" / "ownership_readiness_sanity_cases.json"
CONFIG_FIXTURES = REPO_ROOT / "fixtures" / "export_cases" / "config_boundary_validation_cases.json"

REQUIRED_EXPORT_FIELDS = {
    "fixture_id",
    "export_type",
    "input_snapshot_summary",
    "expected_required_fields",
    "expected_optional_fields",
    "payload",
    "expected_valid",
    "notes",
}

REQUIRED_EXPORT_TYPES = {
    "job_decision_export",
    "digest_export",
    "feedback_history_export",
    "summary_export",
    "partial_sparse_export",
    "placeholder_heavy_export",
}

REQUIRED_OWNERSHIP_FIELDS = {
    "fixture_id",
    "category",
    "snapshot_summary",
    "payload",
    "expected_valid",
    "notes",
}

REQUIRED_OWNERSHIP_CATEGORIES = {
    "owner_scope_placeholder_presence",
    "user_scoped_preference_assumptions",
    "scope_consistency_resume_feedback_export",
    "future_multi_user_boundary_honesty",
    "readiness_not_feature_complete",
    "misleading_readiness_claim_invalid",
}

REQUIRED_CONFIG_FIELDS = {
    "fixture_id",
    "mode",
    "assumption_summary",
    "payload",
    "expected_valid",
    "notes",
}


def _load_cases(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["cases"]


def test_export_fixture_shape_and_coverage() -> None:
    cases = _load_cases(EXPORT_FIXTURES)

    for case in cases:
        assert REQUIRED_EXPORT_FIELDS.issubset(case.keys()), case.get("fixture_id")
        assert isinstance(case["input_snapshot_summary"], str) and case["input_snapshot_summary"].strip()
        assert isinstance(case["expected_required_fields"], list) and case["expected_required_fields"]
        assert isinstance(case["expected_optional_fields"], list)
        assert isinstance(case["payload"], dict), case["fixture_id"]
        assert isinstance(case["expected_valid"], bool), case["fixture_id"]
        assert isinstance(case["notes"], str) and case["notes"].strip()

        assert case["export_type"] == case["payload"].get("export_type"), case["fixture_id"]
        for required in case["expected_required_fields"]:
            assert required in case["payload"], (case["fixture_id"], required)

    export_types = {case["export_type"] for case in cases}
    assert REQUIRED_EXPORT_TYPES.issubset(export_types)


def test_ownership_readiness_fixture_shape_and_coverage() -> None:
    cases = _load_cases(OWNERSHIP_FIXTURES)

    for case in cases:
        assert REQUIRED_OWNERSHIP_FIELDS.issubset(case.keys()), case.get("fixture_id")
        assert isinstance(case["snapshot_summary"], str) and case["snapshot_summary"].strip()
        assert isinstance(case["payload"], dict), case["fixture_id"]
        assert isinstance(case["expected_valid"], bool), case["fixture_id"]
        assert isinstance(case["notes"], str) and case["notes"].strip()

    categories = {case["category"] for case in cases}
    assert REQUIRED_OWNERSHIP_CATEGORIES.issubset(categories)


def test_config_boundary_fixture_shape_and_mode_coverage() -> None:
    cases = _load_cases(CONFIG_FIXTURES)

    for case in cases:
        assert REQUIRED_CONFIG_FIELDS.issubset(case.keys()), case.get("fixture_id")
        assert case["mode"] in {"local_dev", "demo"}, case["fixture_id"]
        assert isinstance(case["assumption_summary"], str) and case["assumption_summary"].strip()
        assert isinstance(case["payload"], dict), case["fixture_id"]
        assert isinstance(case["expected_valid"], bool), case["fixture_id"]
        assert isinstance(case["notes"], str) and case["notes"].strip()

    modes = {case["mode"] for case in cases}
    assert {"local_dev", "demo"}.issubset(modes)
