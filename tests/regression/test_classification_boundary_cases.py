"""Regression checks for classification boundary fixtures."""
from __future__ import annotations

import json
from pathlib import Path

from core.utils.validators.scoring_validators import validate_class_label

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_PATH = REPO_ROOT / "fixtures" / "scoring_cases" / "classification_boundary_cases.json"

REQUIRED_FIELDS = {
    "fixture_id",
    "boundary_category",
    "scenario_summary",
    "raw_text",
    "expected_label",
    "adjacent_label_risk",
    "score_hint_band",
    "primary_boundary_signals",
    "notes",
}

REQUIRED_BOUNDARY_CATEGORIES = {
    "qualified_vs_stretch_boundary",
    "stretch_vs_low_chance_boundary",
    "sponsor_unclear_boundary",
    "high_tech_fit_low_eligibility_boundary",
    "high_eligibility_weak_fit_boundary",
}


def _load_cases() -> list[dict]:
    data = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    return data["cases"]


def test_boundary_fixture_shape_and_enum_sanity() -> None:
    for case in _load_cases():
        assert REQUIRED_FIELDS.issubset(case), case.get("fixture_id")
        assert isinstance(case["scenario_summary"], str) and case["scenario_summary"].strip(), case["fixture_id"]
        assert isinstance(case["raw_text"], str) and case["raw_text"].strip(), case["fixture_id"]

        label_errors, normalized_label = validate_class_label(case["expected_label"])
        adjacent_errors, adjacent_label = validate_class_label(case["adjacent_label_risk"])
        assert not label_errors, (case["fixture_id"], label_errors)
        assert not adjacent_errors, (case["fixture_id"], adjacent_errors)
        assert normalized_label != adjacent_label, case["fixture_id"]

        band = case["score_hint_band"]
        assert isinstance(band, dict), case["fixture_id"]
        assert isinstance(band.get("min"), (int, float)), case["fixture_id"]
        assert isinstance(band.get("max"), (int, float)), case["fixture_id"]
        assert 0.0 <= float(band["min"]) < float(band["max"]) <= 1.0, case["fixture_id"]

        signals = case["primary_boundary_signals"]
        assert isinstance(signals, list) and signals, case["fixture_id"]
        assert all(isinstance(signal, str) and signal.strip() for signal in signals), case["fixture_id"]


def test_boundary_category_coverage() -> None:
    categories = {case["boundary_category"] for case in _load_cases()}
    assert REQUIRED_BOUNDARY_CATEGORIES.issubset(categories)


def test_boundary_cases_have_diverse_label_targets() -> None:
    labels = {
        validate_class_label(case["expected_label"])[1]
        for case in _load_cases()
    }
    assert {"qualified", "stretch", "low_chance"}.issubset(labels)
