"""Tests for domain models and input validation parsers."""

import pytest

from errors import ValidationError
from models import (
    Assessment,
    Mark,
    parse_assessment,
    parse_mark,
    parse_number,
    parse_student,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        pytest.param("15", 15.0, id="str-int"),
        pytest.param(15, 15.0, id="int"),
        pytest.param("2.5", 2.5, id="str-float"),
    ],
)
def test_parse_number_valid_inputs_accepted(raw: object, expected: float) -> None:
    # Arrange & Act
    result = parse_number(raw, "score")

    # Assert
    assert result == expected


@pytest.mark.parametrize(
    "raw",
    [
        pytest.param("abc", id="text"),
        pytest.param(True, id="bool"),
        pytest.param(None, id="none"),
        pytest.param([], id="list"),
        pytest.param("nan", id="nan-string"),
        pytest.param("inf", id="inf-string"),
    ],
)
def test_parse_number_invalid_inputs_rejected(raw: object) -> None:
    # Arrange & Act & Assert
    with pytest.raises(ValidationError):
        parse_number(raw, "score")


def test_zero_total_rejected() -> None:
    """Verify that a zero or negative total raises ValidationError."""
    with pytest.raises(ValidationError, match="'total' must be above 0"):
        parse_assessment({"id": "A1", "title": "Quiz 1", "weight": "10", "total": "0"})

    with pytest.raises(ValidationError, match="'total' must be above 0"):
        Assessment(id="A1", title="Quiz 1", weight=10.0, total=0.0)

    with pytest.raises(ValidationError, match="'total' must be above 0"):
        Assessment(id="A1", title="Quiz 1", weight=10.0, total=-10.0)


def test_negative_score_rejected() -> None:
    """Verify that a negative score raises ValidationError."""
    with pytest.raises(ValidationError, match="'score' cannot be negative"):
        parse_mark({"student": "S1", "assessment": "A1", "score": "-5"})

    with pytest.raises(ValidationError, match="'score' cannot be negative"):
        Mark(student="S1", assessment="A1", score=-1.0)


def test_missing_field_rejected() -> None:
    """Verify that missing required fields raise ValidationError naming the field."""
    with pytest.raises(ValidationError, match="'name' is required"):
        parse_student({"id": "S1"})

    with pytest.raises(ValidationError, match="'id' is required"):
        parse_student({"name": "Ayesha"})

    with pytest.raises(ValidationError, match="'total' is required"):
        parse_assessment({"id": "A1", "title": "Quiz 1", "weight": "10"})

    with pytest.raises(ValidationError, match="'score' is required"):
        parse_mark({"student": "S1", "assessment": "A1"})


def test_non_dict_payload_rejected() -> None:
    """Verify that payloads that are not dictionaries raise ValidationError."""
    with pytest.raises(ValidationError, match="payload must be a JSON object"):
        parse_student("S1")

    with pytest.raises(ValidationError, match="payload must be a JSON object"):
        parse_assessment(123)

    with pytest.raises(ValidationError, match="payload must be a JSON object"):
        parse_mark(["S1", "A1", 15])


def test_valid_assessment_parsed_correctly() -> None:
    """Verify that a valid assessment dictionary parses into an Assessment dataclass."""
    assessment = parse_assessment(
        {"id": "A1", "title": "Midterm Exam", "weight": "30", "total": "100"}
    )
    assert assessment == Assessment(
        id="A1", title="Midterm Exam", weight=30.0, total=100.0
    )
    assert assessment.id == "A1"
    assert assessment.title == "Midterm Exam"
    assert assessment.weight == 30.0
    assert assessment.total == 100.0
