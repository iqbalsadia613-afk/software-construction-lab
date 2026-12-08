"""Report export utilities refactored with SOLID principles."""

import json
from collections.abc import Callable
from typing import Any

Formatter = Callable[[list[dict[str, Any]]], str]


def to_csv(rows: list[dict[str, Any]]) -> str:
    """Format report rows as CSV text."""
    lines = ["id,name,percentage"]
    for row in rows:
        lines.append(f"{row['id']},{row['name']},{row['percentage']}")
    return "\n".join(lines) + "\n"


def to_json(rows: list[dict[str, Any]]) -> str:
    """Format report rows as pretty-printed JSON text."""
    return json.dumps(rows, indent=2) + "\n"


def to_text(rows: list[dict[str, Any]]) -> str:
    """Format report rows as plain text with one line per student."""
    lines = [f"{row['id']} {row['name']} {row['percentage']}" for row in rows]
    return "\n".join(lines) + "\n"


FORMATTERS: dict[str, Formatter] = {
    "csv": to_csv,
    "json": to_json,
    "text": to_text,
}


def render(rows: list[dict[str, Any]], fmt: str) -> str:
    """Look up the formatter for fmt and render rows, or raise ValueError."""
    formatter = FORMATTERS.get(fmt)
    if formatter is None:
        raise ValueError(f"unknown format: {fmt}")
    return formatter(rows)


def export_report(rows: list[dict[str, Any]], fmt: str, path: str) -> None:
    """Export report rows in the requested format to a file path."""
    text = render(rows, fmt)
    with open(path, "w", encoding="utf8") as f:
        f.write(text)
