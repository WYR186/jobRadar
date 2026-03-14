"""Contract tests for export/archive and readiness QA payloads."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from core.utils.validators.export_archive_validators import (
    validate_config_boundary_payload,
    validate_export_archive_payload,
    validate_ownership_readiness_payload,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
EXPORT_CASES = REPO_ROOT / "fixtures" / "export_cases" / "export_archive_contract_cases.json"
OWNERSHIP_CASES = REPO_ROOT / "fixtures" / "export_cases" / "ownership_readiness_sanity_cases.json"
CONFIG_CASES = REPO_ROOT / "fixtures" / "export_cases" / "config_boundary_validation_cases.json"


def _load_cases(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["cases"]


def test_export_archive_contract_cases() -> None:
    for case in _load_cases(EXPORT_CASES):
        payload = case["payload"]
        result = validate_export_archive_payload(payload)

        for required_field in case.get("expected_required_fields", []):
            assert required_field in payload, (case["fixture_id"], required_field)

        assert result.is_valid is case["expected_valid"], (
            case["fixture_id"],
            result.errors,
        )


def test_ownership_readiness_sanity_cases() -> None:
    for case in _load_cases(OWNERSHIP_CASES):
        result = validate_ownership_readiness_payload(case["payload"])
        assert result.is_valid is case["expected_valid"], (
            case["fixture_id"],
            result.errors,
        )


def test_config_boundary_validation_cases() -> None:
    for case in _load_cases(CONFIG_CASES):
        result = validate_config_boundary_payload(case["payload"])
        assert result.is_valid is case["expected_valid"], (
            case["fixture_id"],
            result.errors,
        )


@pytest.mark.skip(
    reason=(
        "waiting on shared contract freeze: export/archive payloads are QA-layer contracts "
        "until shared schema ownership is defined"
    )
)
def test_placeholder_shared_export_archive_schema_contract() -> None:
    """Current assumption: export/archive contracts remain QA-layer in v8 readiness phase."""
