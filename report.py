"""Grade report generation with weighted scoring and letter grade thresholds."""

from typing import Any

GRADE_A = 85
GRADE_B = 70
GRADE_C = 50


def weighted_score(marks: list[dict[str, Any]]) -> float:
    """Compute the weighted total score from a student's marks."""
    score = 0.0
    for mark in marks:
        score += mark["got"] / mark["total"] * mark["weight"]
    return score


def letter_grade(score: float) -> str:
    """Convert a numeric score into a letter grade using named thresholds."""
    if score >= GRADE_A:
        return "A"
    if score >= GRADE_B:
        return "B"
    if score >= GRADE_C:
        return "C"
    return "F"


def build_report(rows: list[dict[str, Any]]) -> str:
    """Build a formatted text report of student scores, grades, and class average."""
    report = ""
    total_score = 0.0
    for student in rows:
        score = weighted_score(student["marks"])
        grade = letter_grade(score)
        report += f"{student['id']} {student['name']} {round(score, 1)} {grade}\n"
        total_score += score
    if rows:
        average = total_score / len(rows)
        average_grade = letter_grade(average)
        report += f"Class average {round(average, 1)} {average_grade}\n"
    return report
