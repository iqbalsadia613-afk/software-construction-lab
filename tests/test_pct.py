"""Tests for the percentage calculation function pct."""

from typing import Any

from gradebook import pct


def test_student_with_no_marks_gives_zero(loaded: dict[str, Any]) -> None:
    # Arrange (provided by loaded fixture: student S1 with no marks)

    # Act
    result = pct("S1")

    # Assert
    assert result == "0"


def test_one_mark_on_quiz_gives_expected_percentage(loaded: dict[str, Any]) -> None:
    # Arrange
    loaded["marks"].append({"student": "S1", "assessment": "A1", "score": "15"})

    # Act
    result = pct("S1")

    # Assert
    assert result == "7.5"


def test_mark_for_nonexistent_assessment_is_ignored(loaded: dict[str, Any]) -> None:
    # Arrange
    loaded["marks"].append({"student": "S1", "assessment": "A1", "score": "15"})
    loaded["marks"].append({"student": "S1", "assessment": "A99", "score": "15"})

    # Act
    result = pct("S1")

    # Assert
    assert result == "7.5"
