"""Domain models and parsers for gradebook-service."""

import math
from dataclasses import dataclass

from errors import ValidationError


@dataclass(frozen=True)
class Student:
    """A registered student in the gradebook."""

    id: str
    name: str

    def __post_init__(self) -> None:
        if not self.id:
            raise ValidationError("'id' cannot be empty")
        if not self.name:
            raise ValidationError("'name' cannot be empty")


@dataclass(frozen=True)
class Assessment:
    """An assessment task with weight and total points."""

    id: str
    title: str
    weight: float
    total: float

    def __post_init__(self) -> None:
        if not self.id:
            raise ValidationError("'id' cannot be empty")
        if not self.title:
            raise ValidationError("'title' cannot be empty")
        if not math.isfinite(self.weight) or self.weight < 0.0 or self.weight > 100.0:
            raise ValidationError("'weight' must be between 0 and 100")
        if not math.isfinite(self.total) or self.total <= 0.0:
            raise ValidationError("'total' must be above 0")


@dataclass(frozen=True)
class Mark:
    """A student's recorded score for an assessment."""

    student: str
    assessment: str
    score: float

    def __post_init__(self) -> None:
        if not self.student:
            raise ValidationError("'student' cannot be empty")
        if not self.assessment:
            raise ValidationError("'assessment' cannot be empty")
        if not math.isfinite(self.score) or self.score < 0.0:
            raise ValidationError("'score' cannot be negative")


def parse_number(raw: object, field: str) -> float:
    """Parse raw input into a finite float or raise ValidationError."""
    if isinstance(raw, bool) or raw is None:
        raise ValidationError(f"'{field}' must be a number or numeric string, got {raw!r}")
    if isinstance(raw, (int, float)):
        val = float(raw)
    elif isinstance(raw, str):
        try:
            val = float(raw)
        except ValueError:
            raise ValidationError(
                f"'{field}' must be a valid number, got {raw!r}"
            ) from None
    else:
        raise ValidationError(f"'{field}' must be a number or numeric string, got {type(raw).__name__}")

    if not math.isfinite(val):
        raise ValidationError(f"'{field}' must be a finite number, got {val!r}")
    return val


def parse_text(raw: object, field: str) -> str:
    """Parse raw input into a non-empty stripped string or raise ValidationError."""
    if not isinstance(raw, str):
        raise ValidationError(f"'{field}' must be a string, got {type(raw).__name__}")
    cleaned = raw.strip()
    if not cleaned:
        raise ValidationError(f"'{field}' cannot be empty or blank")
    return cleaned


def parse_student(payload: object) -> Student:
    """Parse a student payload into a Student dataclass."""
    if not isinstance(payload, dict):
        raise ValidationError("student payload must be a JSON object")
    if "id" not in payload:
        raise ValidationError("'id' is required")
    if "name" not in payload:
        raise ValidationError("'name' is required")

    sid = parse_text(payload["id"], "id")
    name = parse_text(payload["name"], "name")
    return Student(id=sid, name=name)


def parse_assessment(payload: object) -> Assessment:
    """Parse an assessment payload into an Assessment dataclass."""
    if not isinstance(payload, dict):
        raise ValidationError("assessment payload must be a JSON object")
    if "id" not in payload:
        raise ValidationError("'id' is required")
    if "title" not in payload:
        raise ValidationError("'title' is required")
    if "weight" not in payload:
        raise ValidationError("'weight' is required")
    if "total" not in payload:
        raise ValidationError("'total' is required")

    aid = parse_text(payload["id"], "id")
    title = parse_text(payload["title"], "title")
    weight = parse_number(payload["weight"], "weight")
    total = parse_number(payload["total"], "total")
    return Assessment(id=aid, title=title, weight=weight, total=total)


def parse_mark(payload: object) -> Mark:
    """Parse a mark payload into a Mark dataclass."""
    if not isinstance(payload, dict):
        raise ValidationError("mark payload must be a JSON object")
    if "student" not in payload:
        raise ValidationError("'student' is required")
    if "assessment" not in payload:
        raise ValidationError("'assessment' is required")
    if "score" not in payload:
        raise ValidationError("'score' is required")

    student = parse_text(payload["student"], "student")
    assessment = parse_text(payload["assessment"], "assessment")
    score = parse_number(payload["score"], "score")
    return Mark(student=student, assessment=assessment, score=score)
