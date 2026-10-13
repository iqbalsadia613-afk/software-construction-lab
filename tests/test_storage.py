"""Tests for gradebook storage loading and saving using temporary files."""

import json
from pathlib import Path

import pytest

import gradebook


@pytest.fixture
def temp_gradebook_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Redirect gradebook.DATA to a file inside tmp_path for isolation."""
    file_path = tmp_path / "gradebook.json"
    monkeypatch.setattr(gradebook, "DATA", str(file_path))
    return file_path


def test_saved_gradebook_loads_back_unchanged(temp_gradebook_file: Path) -> None:
    # Arrange
    expected_state = {
        "students": {"S1": {"id": "S1", "name": "Alice"}},
        "assessments": {"A1": {"id": "A1", "title": "Quiz 1", "weight": "10", "total": "20"}},
        "marks": [{"student": "S1", "assessment": "A1", "score": "15"}],
    }
    gradebook.STATE = expected_state
    gradebook.save()
    gradebook.STATE = {"students": {}, "assessments": {}, "marks": []}

    # Act
    gradebook.load()

    # Assert
    assert gradebook.STATE == expected_state


def test_load_with_no_file_gives_empty_state(temp_gradebook_file: Path) -> None:
    # Arrange
    gradebook.STATE = {"students": {"S1": {"id": "S1", "name": "Alice"}}, "assessments": {}, "marks": []}

    # Act
    gradebook.load()

    # Assert
    assert gradebook.STATE == {"students": {}, "assessments": {}, "marks": []}


def test_load_corrupt_file_raises_json_decode_error(temp_gradebook_file: Path) -> None:
    # Arrange
    temp_gradebook_file.write_text("{bad", encoding="utf-8")

    # Act & Assert
    with pytest.raises(json.JSONDecodeError):
        gradebook.load()
