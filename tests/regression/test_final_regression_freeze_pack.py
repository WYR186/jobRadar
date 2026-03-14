"""Validation tests for final regression freeze pack manifests."""
from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
FREEZE_PACK = REPO_ROOT / "fixtures" / "qa" / "final_regression_freeze_pack.json"
BOUNDARY_PACK = REPO_ROOT / "fixtures" / "qa" / "boundary_cases_pack.json"

REQUIRED_DOMAINS = {
    "import_normalization",
    "sponsor_detection",
    "extraction_output",
    "score_classification",
    "resume_routing",
    "notifications_digest",
    "feedback_events",
    "export_archive_readiness",
}

REQUIRED_BOUNDARY_CATEGORIES = {
    "sponsor_unclear_boundary",
    "qualified_vs_stretch_boundary",
    "stretch_vs_low_chance_boundary",
    "high_fit_low_eligibility",
    "low_fit_acceptable_eligibility",
    "best_resume_close_call",
    "duplicate_notification_edge",
    "invalid_partial_payload",
    "feedback_illegal_event",
}


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _fixture_ids(path: Path) -> set[str]:
    payload = _load_json(path)
    return {case["fixture_id"] for case in payload.get("cases", []) if "fixture_id" in case}


def test_final_regression_freeze_pack_manifest_is_complete() -> None:
    payload = _load_json(FREEZE_PACK)

    assert payload.get("pack_id") == "final_regression_freeze_pack"
    domains = payload.get("domains")
    assert isinstance(domains, list) and domains

    domain_names = {domain["domain"] for domain in domains}
    assert REQUIRED_DOMAINS.issubset(domain_names)

    for domain in domains:
        fixtures = domain.get("representative_fixtures", [])
        tests = domain.get("representative_tests", [])
        docs = domain.get("representative_docs", [])

        assert isinstance(fixtures, list) and fixtures, domain.get("domain")
        assert isinstance(tests, list) and tests, domain.get("domain")
        assert isinstance(docs, list) and docs, domain.get("domain")

        for rel_path in fixtures + tests + docs:
            assert isinstance(rel_path, str) and rel_path.strip(), domain.get("domain")
            abs_path = REPO_ROOT / rel_path
            assert abs_path.exists(), (domain.get("domain"), rel_path)

    acceptance = payload.get("acceptance_artifacts")
    assert isinstance(acceptance, dict)
    for section in ("fixtures", "docs", "tests"):
        paths = acceptance.get(section, [])
        assert isinstance(paths, list) and paths
        for rel_path in paths:
            abs_path = REPO_ROOT / rel_path
            assert abs_path.exists(), ("acceptance_artifacts", section, rel_path)


def test_boundary_cases_pack_references_real_fixture_ids() -> None:
    payload = _load_json(BOUNDARY_PACK)

    assert payload.get("pack_id") == "boundary_cases_pack"
    categories = payload.get("categories")
    assert isinstance(categories, list) and categories

    category_names = {entry["category"] for entry in categories}
    assert REQUIRED_BOUNDARY_CATEGORIES.issubset(category_names)

    cache: dict[Path, set[str]] = {}

    for entry in categories:
        cases = entry.get("cases", [])
        assert isinstance(cases, list) and cases, entry["category"]

        for ref in cases:
            rel_file = ref["fixture_file"]
            fixture_id = ref["fixture_id"]
            fixture_path = REPO_ROOT / rel_file
            assert fixture_path.exists(), (entry["category"], rel_file)

            if fixture_path not in cache:
                cache[fixture_path] = _fixture_ids(fixture_path)

            assert fixture_id in cache[fixture_path], (entry["category"], fixture_id)
