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
    loaded: dict[str, Any], marks: list[dict[str, str]], expected: str
) -> None:
    # Arrange
    loaded["marks"].extend(marks)

    # Act
    result = pct("S1")

    # Assert
    assert result == expected


def test_mark_for_nonexistent_assessment_is_ignored(loaded: dict[str, Any]) -> None:
    # Arrange
    loaded["marks"].append({"student": "S1", "assessment": "A1", "score": "15"})
    loaded["marks"].append({"student": "S1", "assessment": "A99", "score": "15"})

    # Act
    result = pct("S1")

    # Assert
    assert result == "7.5"
