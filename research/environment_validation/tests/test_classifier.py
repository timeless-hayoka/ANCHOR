"""Synthetic classification contract; not evidence of real-world exposure."""
import pytest

from research.environment_validation.classifier import classify


BASE = dict(hardware_affected=True, runtime_affected=True,
            patch_verified=False, workaround_active=False,
            reachable=True, contradictory=False,
            evidence_refs=("fixture:synthetic",))


@pytest.mark.parametrize("changes,expected", [
    ({}, "confirmed_exposed"),
    ({"hardware_affected": False}, "not_affected"),
    ({"patch_verified": True}, "not_affected"),
    ({"workaround_active": True}, "mitigated"),
    ({"workaround_active": None}, "insufficient_evidence"),
    ({"hardware_affected": None}, "insufficient_evidence"),
    ({"runtime_affected": None}, "insufficient_evidence"),
    ({"patch_verified": None}, "insufficient_evidence"),
    ({"reachable": None}, "potentially_exposed"),
    ({"contradictory": True}, "insufficient_evidence"),
    ({"evidence_refs": ()}, "insufficient_evidence"),
])
def test_classification_contract(changes, expected):
    result = classify(**(BASE | changes))
    assert result.status == expected


def test_deterministic_result():
    assert classify(**BASE) == classify(**BASE)


def test_result_preserves_evidence():
    result = classify(**BASE)
    assert result.evidence_refs == BASE["evidence_refs"]
    assert result.reasoning


def test_unknown_conditions_are_reported():
    result = classify(**(BASE | {"hardware_affected": None}))
    assert "hardware_affected" in result.unresolved
