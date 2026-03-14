"""Contract tests for resume routing QA payload shape."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from core.utils.validators.scoring_validators import validate_resume_route_payload

REPO_ROOT = Path(__file__).resolve().parents[2]
ROUTE_PAYLOAD_FIXTURES = REPO_ROOT / "fixtures" / "scoring_cases" / "resume_route_payload_contract_cases.json"


def _load_cases() -> list[dict]:
    data = json.loads(ROUTE_PAYLOAD_FIXTURES.read_text(encoding="utf-8"))
    return data["cases"]


def test_resume_route_payload_contract_cases() -> None:
    for case in _load_cases():
        result = validate_resume_route_payload(case["payload"])
        assert result.is_valid is case["expected_valid"], (
            case["fixture_id"],
            result.errors,
        )


@pytest.mark.skip(
    reason=(
        "waiting on shared contract freeze: dedicated resume route payload is currently "
        "a QA-layer contract and may later be folded into shared ScoreResult outputs"
    )
)
def test_placeholder_shared_resume_route_payload_contract() -> None:
    """Current assumption: resume route payload remains QA-layer until shared fields freeze."""
