"""Regression checks for final acceptance/sign-off artifact pack."""
from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

ACCEPTANCE_MATRIX = REPO_ROOT / "fixtures" / "qa" / "final_acceptance_matrix.json"
QA_SIGNOFF = REPO_ROOT / "fixtures" / "qa" / "qa_signoff_summary.json"
RISK_CATALOG = REPO_ROOT / "fixtures" / "qa" / "known_risks_catalog.json"
DEMO_PACK = REPO_ROOT / "fixtures" / "qa" / "demo_safe_scenario_pack.json"
CONTRACT_PASS = REPO_ROOT / "fixtures" / "qa" / "final_contract_validation_pass.json"
BOUNDARY_PACK = REPO_ROOT / "fixtures" / "qa" / "boundary_cases_pack.json"

REQUIRED_ACCEPTANCE_DOMAINS = {
    "import_normalization",
    "sponsor_detection",
    "extraction_output",
    "score_classification",
    "resume_routing",
    "notifications_digest",
    "feedback_events",
    "export_archive_readiness",
    "aggregate_read_apis",
}

REQUIRED_CONTRACT_OBJECTS = {
    "CanonicalJob",
    "ExtractionResult",
    "ScoreResult",
    "NotificationPayload",
    "FeedbackEvent",
    "ExportArchivePayload",
    "AggregateOrDetailPayload",
}

REQUIRED_QA_DOCS = {
    REPO_ROOT / "docs" / "qa" / "final_acceptance_matrix.md",
    REPO_ROOT / "docs" / "qa" / "qa_signoff_summary.md",
    REPO_ROOT / "docs" / "qa" / "known_risks_catalog.md",
    REPO_ROOT / "docs" / "qa" / "demo_safe_scenario_pack.md",
    REPO_ROOT / "docs" / "qa" / "final_contract_validation_pass.md",
    REPO_ROOT / "docs" / "qa" / "export_validation.md",
    REPO_ROOT / "docs" / "qa" / "archive_contract_matrix.md",
    REPO_ROOT / "docs" / "qa" / "ownership_readiness_sanity.md",
    REPO_ROOT / "docs" / "qa" / "config_boundary_validation.md",
}


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _fixture_ids(path: Path) -> set[str]:
    payload = _load_json(path)
    return {
        case["fixture_id"]
        for case in payload.get("cases", [])
        if isinstance(case, dict) and "fixture_id" in case
    }


def test_acceptance_fixtures_exist_and_parse() -> None:
    for path in (ACCEPTANCE_MATRIX, QA_SIGNOFF, RISK_CATALOG, DEMO_PACK, CONTRACT_PASS):
        assert path.exists(), path
        payload = _load_json(path)
        assert isinstance(payload, dict)


def test_final_acceptance_matrix_domain_coverage() -> None:
    payload = _load_json(ACCEPTANCE_MATRIX)

    assert payload.get("matrix_id") == "final_acceptance_matrix"
    domains = payload.get("domains", [])
    assert isinstance(domains, list) and domains

    domain_names = {item.get("domain") for item in domains}
    assert REQUIRED_ACCEPTANCE_DOMAINS.issubset(domain_names)

    for item in domains:
        assert item.get("current_status") in {"pass", "partial", "risky"}
        assert isinstance(item.get("demo_safe"), bool)
        assert isinstance(item.get("capability"), str) and item["capability"].strip()
        assert isinstance(item.get("notes"), str) and item["notes"].strip()
        assert isinstance(item.get("representative_tests"), list)
        assert isinstance(item.get("representative_fixtures"), list)

        for rel_path in item["representative_tests"] + item["representative_fixtures"]:
            abs_path = REPO_ROOT / rel_path
            assert abs_path.exists(), (item.get("domain"), rel_path)


def test_qa_signoff_boundary_risks_map_to_boundary_pack() -> None:
    signoff = _load_json(QA_SIGNOFF)
    boundary = _load_json(BOUNDARY_PACK)

    assert signoff.get("decision") in {"conditional_signoff", "signoff"}
    assert isinstance(signoff.get("critical_issues"), list)
    assert isinstance(signoff.get("non_critical_issues"), list)

    boundary_categories = {
        entry["category"]
        for entry in boundary.get("categories", [])
        if isinstance(entry, dict) and "category" in entry
    }
    highest_risk = set(signoff.get("highest_risk_boundaries", []))
    assert highest_risk
    assert highest_risk.issubset(boundary_categories)


def test_known_risk_catalog_guards_point_to_real_assets() -> None:
    payload = _load_json(RISK_CATALOG)

    assert payload.get("catalog_id") == "known_risks_catalog"
    risks = payload.get("risks", [])
    assert isinstance(risks, list) and risks

    for risk in risks:
        assert risk.get("severity") in {"high", "medium", "low"}
        guard_paths = risk.get("regression_guard", [])
        assert isinstance(guard_paths, list) and guard_paths
        for rel_path in guard_paths:
            abs_path = REPO_ROOT / rel_path
            assert abs_path.exists(), (risk.get("risk_id"), rel_path)


def test_demo_safe_scenario_pack_references_real_fixture_ids() -> None:
    payload = _load_json(DEMO_PACK)

    assert payload.get("pack_id") == "demo_safe_scenario_pack"
    scenarios = payload.get("stable_scenarios", [])
    assert isinstance(scenarios, list) and scenarios

    cache: dict[Path, set[str]] = {}

    for scenario in scenarios:
        assert scenario.get("demo_safe") is True
        refs = scenario.get("fixture_refs", [])
        assert isinstance(refs, list) and refs

        for ref in refs:
            rel_path, fixture_id = ref.split("#", maxsplit=1)
            fixture_path = REPO_ROOT / rel_path
            assert fixture_path.exists(), (scenario.get("scenario_id"), ref)

            if fixture_path not in cache:
                cache[fixture_path] = _fixture_ids(fixture_path)
            assert fixture_id in cache[fixture_path], (scenario.get("scenario_id"), ref)

    avoid = payload.get("avoid_live_demo_scenarios", [])
    assert isinstance(avoid, list) and avoid


def test_final_contract_validation_pass_object_coverage() -> None:
    payload = _load_json(CONTRACT_PASS)

    assert payload.get("pass_id") == "final_contract_validation_pass"
    assert payload.get("validation_outcome") in {
        "pass",
        "pass_with_non_critical_risks",
        "partial",
    }

    objects = payload.get("objects", [])
    assert isinstance(objects, list) and objects
    object_names = {entry.get("object") for entry in objects}
    assert REQUIRED_CONTRACT_OBJECTS.issubset(object_names)

    for entry in objects:
        assert entry.get("outcome") in {"pass", "partial", "risky"}
        assert isinstance(entry.get("critical_issues"), list)
        assert isinstance(entry.get("non_critical_issues"), list)
        assert isinstance(entry.get("unstable_fields_or_areas"), list)
        assert isinstance(entry.get("tests"), list)

        for rel_path in entry.get("tests", []):
            abs_path = REPO_ROOT / rel_path
            assert abs_path.exists(), (entry.get("object"), rel_path)


def test_acceptance_docs_exist_and_reference_sources() -> None:
    for path in REQUIRED_QA_DOCS:
        assert path.exists(), path
        text = path.read_text(encoding="utf-8")
        assert "Last updated: 2026-03-13" in text, path
        assert "Source of truth:" in text, path
