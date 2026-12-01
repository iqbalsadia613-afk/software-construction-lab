"""Tests for the percentage calculation function pct."""

from typing import Any

import pytest

from gradebook import pct


@pytest.mark.parametrize(
    ("marks", "expected"),
    [
        pytest.param([], "0", id="no-marks"),
        pytest.param([{"student": "S1", "assessment": "A1", "score": "15"}], "7.5", id="a1-15"),
        pytest.param([{"student": "S1", "assessment": "A1", "score": "20"}], "10.0", id="a1-20"),
        pytest.param([{"student": "S1", "assessment": "A1", "score": "0"}], "0.0", id="a1-0"),
        pytest.param(
            [
                {"student": "S1", "assessment": "A1", "score": "15"},
                {"student": "S1", "assessment": "A2", "score": "40"},
            ],
            "31.5",
            id="a1-15-a2-40",
        ),
    ],
)
def test_pct_calculation_for_student(
    state: dict[str, Any], marks: list[dict[str, str]], expected: str
) -> None:
    # Arrange
    state["marks"].extend(marks)

    # Act
    result = pct(state, "S1")

    # Assert
    assert result == expected


def test_mark_for_nonexistent_assessment_is_ignored(state: dict[str, Any]) -> None:
    # Arrange
    state["marks"].append({"student": "S1", "assessment": "A1", "score": "15"})
    state["marks"].append({"student": "S1", "assessment": "A99", "score": "15"})

    # Act
    result = pct(state, "S1")

    # Assert
    assert result == "7.5"


def test_pct_accepts_explicit_state(state: dict[str, Any]) -> None:
    state["marks"].append({"student": "S1", "assessment": "A1", "score": "15"})

    result = pct(state, "S1")

    assert result == "7.5"
