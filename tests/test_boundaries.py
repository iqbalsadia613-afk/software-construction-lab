"""Boundary tests for assessment weight, total, and mark score edges."""

from typing import Any
from unittest.mock import Mock

import pytest

from errors import ValidationError
from gradebook import add_mark
from models import Assessment, Mark


@pytest.mark.parametrize("weight", [0.0, 100.0])
def test_assessment_weight_accepted_boundaries(weight: float) -> None:
    assessment = Assessment(id="A_valid", title="Test", weight=weight, total=100.0)
    assert assessment.weight == weight


@pytest.mark.parametrize("weight", [-0.01, 100.01])
def test_assessment_weight_rejected_boundaries(weight: float) -> None:
    with pytest.raises(ValidationError):
        Assessment(id="A_invalid", title="Test", weight=weight, total=100.0)


@pytest.mark.parametrize("total", [0.01])
def test_assessment_total_accepted_boundaries(total: float) -> None:
    assessment = Assessment(id="A_valid", title="Test", weight=10.0, total=total)
    assert assessment.total == total


@pytest.mark.parametrize("total", [0.0])
def test_assessment_total_rejected_boundaries(total: float) -> None:
    with pytest.raises(ValidationError):
        Assessment(id="A_invalid", title="Test", weight=10.0, total=total)


@pytest.mark.parametrize("score", [0.0, 20.0])
def test_add_mark_accepted_score_boundaries(score: float, state: dict[str, Any]) -> None:
    mock_save = Mock()
    mark = Mark(student="S1", assessment="A1", score=score)
    add_mark(state, mark, lambda: "2026-10-20 00:00:00", mock_save)

    assert len(state["marks"]) == 1
    assert state["marks"][0]["score"] == score
    mock_save.assert_called_once()


@pytest.mark.parametrize("score", [-0.01, 20.01])
def test_add_mark_rejected_score_boundaries(score: float, state: dict[str, Any]) -> None:
    mock_save = Mock()
    initial_marks_count = len(state["marks"])

    with pytest.raises(ValidationError):
        mark = Mark(student="S1", assessment="A1", score=score)
        add_mark(state, mark, lambda: "2026-10-20 00:00:00", mock_save)

    assert len(state["marks"]) == initial_marks_count
    mock_save.assert_not_called()
