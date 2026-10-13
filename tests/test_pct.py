"""Tests for the percentage calculation function pct."""

import pytest

import gradebook
from gradebook import pct


def test_student_with_no_marks_gives_zero(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    state = {
        "students": {"S1": {"id": "S1", "name": "Student 1"}},
        "assessments": {"A1": {"id": "A1", "title": "Quiz 1", "weight": "10", "total": "20"}},
        "marks": [],
    }
    monkeypatch.setattr(gradebook, "STATE", state)

    # Act
    result = pct("S1")

    # Assert
    assert result == "0"


def test_one_mark_on_quiz_gives_expected_percentage(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    state = {
        "students": {"S1": {"id": "S1", "name": "Student 1"}},
        "assessments": {"A1": {"id": "A1", "title": "Quiz 1", "weight": "10", "total": "20"}},
        "marks": [{"student": "S1", "assessment": "A1", "score": "15"}],
    }
    monkeypatch.setattr(gradebook, "STATE", state)

    # Act
    result = pct("S1")

    # Assert
    assert result == "7.5"


def test_mark_for_nonexistent_assessment_is_ignored(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    state = {
        "students": {"S1": {"id": "S1", "name": "Student 1"}},
        "assessments": {"A1": {"id": "A1", "title": "Quiz 1", "weight": "10", "total": "20"}},
        "marks": [
            {"student": "S1", "assessment": "A1", "score": "15"},
            {"student": "S1", "assessment": "A99", "score": "15"},
        ],
    }
    monkeypatch.setattr(gradebook, "STATE", state)

    # Act
    result = pct("S1")

    # Assert
    assert result == "7.5"
