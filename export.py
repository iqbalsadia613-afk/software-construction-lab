"""Report export utilities refactored with SOLID principles."""

import json
from typing import Any


def to_csv(rows: list[dict[str, Any]]) -> str:
    """Format report rows as CSV text."""
    lines = ["id,name,percentage"]
    for row in rows:
        lines.append(f"{row['id']},{row['name']},{row['percentage']}")
    return "\n".join(lines) + "\n"


def to_json(rows: list[dict[str, Any]]) -> str:
    """Format report rows as pretty-printed JSON text."""
    return json.dumps(rows, indent=2) + "\n"


def export_report(rows: list[dict[str, Any]], fmt: str, path: str) -> None:
    """Export report rows in the requested format to a file path."""
    if fmt == "csv":
        text = to_csv(rows)
    elif fmt == "json":
        text = to_json(rows)
    else:
        raise ValueError(f"unknown format: {fmt}")
    with open(path, "w", encoding="utf8") as f:
        f.write(text)
