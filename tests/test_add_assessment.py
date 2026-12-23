"""Tests for add_assessment function with business rules and persistence seam."""

from typing import Any
from unittest.mock import Mock

import pytest

from errors import ConflictError, ValidationError
from gradebook import add_assessment
from models import Assessment


def test_valid_assessment_is_stored_and_saved_once(state: dict[str, Any]) -> None:
    mock_save = Mock()
    assessment = Assessment(id="A3", title="Final Exam", weight=50.0, total=100.0)

    record = add_assessment(state, assessment, mock_save)

    assert "A3" in state["assessments"]
    assert state["assessments"]["A3"]["title"] == "Final Exam"
    assert record["id"] == "A3"
    mock_save.assert_called_once()


def test_assessment_exceeding_total_weight_raises_and_does_not_save(
    state: dict[str, Any],
) -> None:
    mock_save = Mock()
    assessment = Assessment(id="A3", title="Massive Project", weight=65.0, total=100.0)

    with pytest.raises(ValidationError, match="100"):
        add_assessment(state, assessment, mock_save)

    assert "A3" not in state["assessments"]
    mock_save.assert_not_called()


def test_assessment_with_existing_id_raises_conflict_and_does_not_save(
    state: dict[str, Any],
) -> None:
    mock_save = Mock()
    assessment = Assessment(id="A1", title="Duplicate Quiz", weight=10.0, total=20.0)

    with pytest.raises(ConflictError):
        add_assessment(state, assessment, mock_save)

    mock_save.assert_not_called()


def test_failed_save_leaves_no_trace(state: dict[str, Any]) -> None:
    def failing_save() -> None:
        raise OSError("disk full")

    with pytest.raises(OSError):
        add_assessment(state, Assessment("A3", "Final", 10.0, 50.0), failing_save)

    assert "A3" not in state["assessments"]
