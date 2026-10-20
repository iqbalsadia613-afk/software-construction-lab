"""Property-based tests using Hypothesis."""

import unittest.mock
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st

import gradebook
from gradebook import add_mark
from models import Mark


@pytest.mark.xfail(strict=True, reason="duplicate marks are all counted")
@given(scores=st.lists(st.integers(min_value=0, max_value=20), min_size=1, max_size=5))
def test_pct_does_not_exceed_weight(scores: list[int]) -> None:
    state: dict[str, Any] = {
        "students": {"S1": {"id": "S1", "name": "Student 1"}},
        "assessments": {"A1": {"id": "A1", "title": "Quiz 1", "weight": "10", "total": "20"}},
        "marks": [],
    }
    for s in scores:
        add_mark(
            state,
            Mark(student="S1", assessment="A1", score=float(s)),
            lambda: "2026-10-20 00:00:00",
            lambda: None,
        )

    with unittest.mock.patch.object(gradebook, "STATE", state):
        assert float(gradebook.pct("S1")) <= 10
