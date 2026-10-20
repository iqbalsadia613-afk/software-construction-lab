"""Tests for add_mark seam function using stub clock, fake state, and mock save."""

from typing import Any
from unittest.mock import Mock

import pytest

from errors import NotFoundError, ValidationError
from gradebook import add_mark
from models import Mark


def stub_clock() -> str:
    """Stub clock function returning a fixed timestamp."""
    return "2026-10-12 09:00:00"


def test_valid_mark_stored_as_expected_dict(state: dict[str, Any]) -> None:
    # Arrange
    mark = Mark(student="S1", assessment="A1", score=15.0)
    save = Mock()

    # Act
    add_mark(state, mark, stub_clock, save)

    # Assert
    assert state["marks"] == [
        {
            "student": "S1",
            "assessment": "A1",
            "score": 15.0,
            "at": "2026-10-12 09:00:00",
        }
    ]


def test_valid_mark_calls_save_exactly_once(state: dict[str, Any]) -> None:
    # Arrange
    mark = Mark(student="S1", assessment="A1", score=15.0)
    save = Mock()

    # Act
    add_mark(state, mark, stub_clock, save)

    # Assert
    save.assert_called_once_with()


@pytest.mark.parametrize(
    ("mark", "expected_exception"),
    [
        pytest.param(
            Mark(student="UNKNOWN", assessment="A1", score=15.0),
            NotFoundError,
            id="unknown-student",
        ),
        pytest.param(
            Mark(student="S1", assessment="UNKNOWN", score=15.0),
            NotFoundError,
            id="unknown-assessment",
        ),
        pytest.param(
            Mark(student="S1", assessment="A1", score=25.0),
            ValidationError,
            id="score-above-total",
        ),
    ],
)
def test_invalid_mark_raises_exception_and_does_not_save(
    state: dict[str, Any], mark: Mark, expected_exception: type[Exception]
) -> None:
    # Arrange
    save = Mock()

    # Act & Assert
    with pytest.raises(expected_exception):
        add_mark(state, mark, stub_clock, save)

    assert state["marks"] == []
    save.assert_not_called()


def test_duplicate_mark_replaces_old_mark_with_new_score(state: dict[str, Any]) -> None:
    # Arrange
    first_mark = Mark(student="S1", assessment="A1", score=5.0)
    second_mark = Mark(student="S1", assessment="A1", score=18.0)
    save = Mock()

    # Act
    add_mark(state, first_mark, stub_clock, save)
    add_mark(state, second_mark, stub_clock, save)

    # Assert
    assert len(state["marks"]) == 1
    assert state["marks"][0]["score"] == 18.0
