"""Shared pytest fixtures for gradebook-service tests."""

from typing import Any

import pytest

import gradebook


@pytest.fixture
def state() -> dict[str, Any]:
    """Provide a baseline gradebook state with students and assessments but no marks."""
    return {
        "students": {"S1": {"id": "S1", "name": "Student 1"}},
        "assessments": {
            "A1": {"id": "A1", "title": "Quiz 1", "weight": "10", "total": "20"},
            "A2": {"id": "A2", "title": "Quiz 2", "weight": "30", "total": "50"},
        },
        "marks": [],
    }


@pytest.fixture
def loaded(monkeypatch: pytest.MonkeyPatch, state: dict[str, Any]) -> dict[str, Any]:
    """Inject the fixture state into gradebook.STATE using monkeypatch."""
    monkeypatch.setattr(gradebook, "STATE", state)
    return state
