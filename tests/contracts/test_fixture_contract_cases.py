"""Contract tests driven by extraction/scoring fixture files."""
from __future__ import annotations

import json
from pathlib import Path

from core.utils.validators.contract_validators import (
    validate_extraction_result,
    validate_score_result,
)
from core.utils.validators.scoring_validators import validate_scoring_decision_payload

REPO_ROOT = Path(__file__).resolve().parents[2]
EXTRACTION_FIXTURES = REPO_ROOT / "fixtures" / "extraction_cases" / "extraction_contract_cases.json"
SCORING_FIXTURES = REPO_ROOT / "fixtures" / "scoring_cases" / "scoring_contract_cases.json"
DECISION_FIXTURES = REPO_ROOT / "fixtures" / "scoring_cases" / "scoring_decision_contract_cases.json"


def _load_cases(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["cases"]


def test_extraction_contract_cases() -> None:
    for case in _load_cases(EXTRACTION_FIXTURES):
        result = validate_extraction_result(case["payload"])
        assert result.is_valid is case["expected_valid"], (
            case["fixture_id"],
            result.errors,
        )


def test_scoring_contract_cases() -> None:
    for case in _load_cases(SCORING_FIXTURES):
        result = validate_score_result(case["payload"])
        assert result.is_valid is case["expected_valid"], (
            case["fixture_id"],
            result.errors,
        )


def test_scoring_decision_contract_cases() -> None:
    for case in _load_cases(DECISION_FIXTURES):
        result = validate_scoring_decision_payload(case["payload"])
        assert result.is_valid is case["expected_valid"], (
            case["fixture_id"],
            result.errors,
        )
