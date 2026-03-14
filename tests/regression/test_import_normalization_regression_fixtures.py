"""Regression checks for import/normalization fixture assets."""
from __future__ import annotations

import json
from pathlib import Path

from core.services.dedup import _normalize_location_for_dedup, _normalize_title_for_dedup
from core.services.normalization import normalize_company_for_dedup, normalize_job_input

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_PATH = REPO_ROOT / "fixtures" / "import_cases" / "import_normalization_regression_cases.json"

REQUIRED_FIELDS = {"fixture_id", "category", "input", "expected", "notes"}


def _load_cases() -> list[dict]:
    data = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    return data["cases"]


def test_import_normalization_fixture_shape() -> None:
    for case in _load_cases():
        assert REQUIRED_FIELDS.issubset(case.keys()), case.get("fixture_id")
        assert isinstance(case["input"], dict), case["fixture_id"]
        assert isinstance(case["expected"], dict), case["fixture_id"]


def test_import_normalization_cases() -> None:
    for case in _load_cases():
        if case["category"] == "dedup_company_suffix_normalization":
            continue

        inp = case["input"]
        expected = case["expected"]

        canonical = normalize_job_input(
            job_id=inp["job_id"],
            title=inp["title"],
            company=inp["company"],
            raw_text=inp["raw_text"],
            source=inp["source"],
            source_url=inp.get("source_url"),
            location=inp.get("location"),
        )

        assert canonical.title == expected["title"], case["fixture_id"]
        assert canonical.company == expected["company"], case["fixture_id"]

        if expected["remote"] is None:
            assert canonical.remote is None, case["fixture_id"]
        else:
            assert canonical.remote == expected["remote"], case["fixture_id"]

        assert canonical.job_type.value == expected["job_type"], case["fixture_id"]
        assert canonical.level.value == expected["level"], case["fixture_id"]
        assert canonical.sponsorship_status.value == expected["sponsorship_status"], case["fixture_id"]


def test_dedup_normalization_case() -> None:
    target = next(
        case
        for case in _load_cases()
        if case["category"] == "dedup_company_suffix_normalization"
    )

    inp = target["input"]
    expected = target["expected"]

    normalized_companies = {
        normalize_company_for_dedup(name)
        for name in inp["company_variants"]
    }
    assert len(normalized_companies) == 1, target["fixture_id"]
    assert expected["normalized_company_for_dedup"] in normalized_companies

    normalized_title = _normalize_title_for_dedup(inp["title"])
    assert normalized_title == expected["normalized_title_for_dedup"], target["fixture_id"]

    normalized_location = _normalize_location_for_dedup(inp["location"])
    assert normalized_location == expected["normalized_location_for_dedup"], target["fixture_id"]
