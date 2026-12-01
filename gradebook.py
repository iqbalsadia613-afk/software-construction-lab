"""The department gradebook service with boundary validation and typed models."""

import datetime
import http.server
import json
import logging
import sys
from collections.abc import Callable
from typing import Any

from errors import ConflictError, NotFoundError, ValidationError
from models import Assessment, Mark, parse_assessment, parse_mark, parse_student
from rules import ensure_weight_fits

DATA: str = "gradebook.json"
DEFAULT_PORT = 8000
STATE: dict[str, Any] = {"students": {}, "assessments": {}, "marks": []}

logger = logging.getLogger("gradebook")
log = logger
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


def load() -> None:
    """Load gradebook state from disk or initialize empty state."""
    global STATE
    try:
        with open(DATA, encoding="utf-8") as f:
            STATE = json.load(f)
    except FileNotFoundError:
        STATE = {"students": {}, "assessments": {}, "marks": []}


def save() -> None:
    """Save gradebook state to disk."""
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(STATE, f, indent=2)


def pct(state: dict[str, Any], sid: str) -> str:
    """Calculate total percentage earned by a student across all assessments."""
    total = 0.0
    got = 0.0
    for m in state["marks"]:
        if m["student"] == sid:
            assessment = state["assessments"].get(m["assessment"])
            if assessment:
                got += float(m["score"]) * float(assessment["weight"]) / float(assessment["total"])
                total += float(assessment["weight"])
    if total == 0:
        return "0"
    return str(round(got, 2))


def now() -> str:
    """Return the current UTC timestamp as an ISO string."""
    return str(datetime.datetime.now(datetime.timezone.utc))


def add_mark(
    state: dict[str, Any],
    mark: Mark,
    now: Callable[[], str],
    save: Callable[[], None],
) -> None:
    """Validate student, assessment, and score limit, append to state marks, and persist."""
    # All checks come first, so a rejected mark leaves no trace.
    if mark.student not in state["students"]:
        raise NotFoundError(f"student '{mark.student}' not found")
    if mark.assessment not in state["assessments"]:
        raise NotFoundError(f"assessment '{mark.assessment}' not found")
    assessment_data = state["assessments"][mark.assessment]
    assessment_total = float(assessment_data["total"])
    if mark.score > assessment_total:
        raise ValidationError(
            f"'score' ({mark.score}) cannot be greater than assessment total ({assessment_total})"
        )

    state["marks"] = [
        m
        for m in state["marks"]
        if not (m["student"] == mark.student and m["assessment"] == mark.assessment)
    ]

    record = {
        "student": mark.student,
        "assessment": mark.assessment,
        "score": mark.score,
        "at": now(),
    }
    state["marks"].append(record)
    save()


def add_assessment(
    state: dict[str, Any],
    assessment: Assessment,
    save: Callable[[], None],
) -> dict[str, Any]:
    """Validate uniqueness and total weight limits, store assessment, and persist."""
    if assessment.id in state["assessments"]:
        raise ConflictError(f"assessment '{assessment.id}' already exists")
    existing_weights = [float(a["weight"]) for a in state["assessments"].values()]
    ensure_weight_fits(existing_weights, assessment.weight)
    record = {
        "id": assessment.id,
        "title": assessment.title,
        "weight": str(assessment.weight),
        "total": str(assessment.total),
    }
    state["assessments"][assessment.id] = record
    try:
        save()
    except Exception:
        del state["assessments"][assessment.id]
        log.warning("could not save assessment %s; change rolled back", assessment.id)
        raise
    return record


class Handler(http.server.BaseHTTPRequestHandler):
    """HTTP request handler for the gradebook API."""

    def log_message(self, format: str, *args: Any) -> None:
        """Suppress default HTTP server stderr output."""

    def _send(self, code: int, obj: object) -> None:
        """Send JSON response with HTTP status code and headers."""
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _handle_request(self, fn: Callable[[], tuple[int, object]]) -> None:
        """Error boundary converting application exceptions into HTTP responses."""
        try:
            status, body = fn()
        except ValidationError as err:
            status, body = 400, {"error": str(err)}
        except NotFoundError as err:
            status, body = 404, {"error": str(err)}
        except ConflictError as err:
            status, body = 409, {"error": str(err)}
        except Exception:
            logger.exception("Unexpected error processing request")
            status, body = 500, {"error": "internal error"}
        self._send(status, body)

    def _read_json(self) -> dict[str, Any]:
        """Read and parse JSON payload from request body."""
        content_len_raw = self.headers.get("Content-Length")
        if content_len_raw is None:
            raise ValidationError("missing Content-Length header")
        try:
            length = int(content_len_raw)
        except ValueError:
            raise ValidationError("Content-Length must be a number") from None
        if length < 0:
            raise ValidationError("Content-Length cannot be negative")

        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw)
        except ValueError:
            raise ValidationError("body must be valid JSON") from None

        if not isinstance(payload, dict):
            raise ValidationError("body must be a JSON object")
        return payload

    def _get(self) -> tuple[int, object]:
        """Dispatch and handle GET requests."""
        if self.path == "/students":
            return 200, list(STATE["students"].values())
        if self.path.startswith("/students/"):
            sid = self.path.split("?")[0].removeprefix("/students/").rstrip("/")
            if not sid:
                raise NotFoundError("student id required")
            if sid in STATE["students"]:
                s = dict(STATE["students"][sid])
                s["percentage"] = pct(STATE, sid)
                return 200, s
            raise NotFoundError(f"student '{sid}' not found")
        if self.path == "/assessments":
            return 200, list(STATE["assessments"].values())
        if self.path == "/report":
            out = []
            for sid in STATE["students"]:
                out.append(
                    {"id": sid, "name": STATE["students"][sid]["name"], "pct": pct(STATE, sid)}
                )
            return 200, out
        raise NotFoundError(f"unknown route '{self.path}'")

    get_response = _get

    def do_GET(self) -> None:
        """Handle incoming GET requests via error boundary."""
        self._handle_request(self._get)

    def post_response(self) -> tuple[int, object]:
        """Dispatch and handle POST requests with boundary validation."""
        payload = self._read_json()

        if self.path == "/students":
            student = parse_student(payload)
            if student.id in STATE["students"]:
                raise ConflictError(f"student '{student.id}' already exists")
            record = {
                "id": student.id,
                "name": student.name,
                "joined": str(datetime.datetime.now(datetime.timezone.utc)),
            }
            STATE["students"][student.id] = record
            save()
            return 200, record

        if self.path == "/assessments":
            assessment = parse_assessment(payload)
            record = add_assessment(STATE, assessment, save)
            return 200, record

        if self.path == "/marks":
            mark = parse_mark(payload)
            add_mark(STATE, mark, now, save)
            logger.info("recorded mark for %s score %s", mark.student, mark.score)
            return 200, {"ok": True}

        raise NotFoundError(f"unknown route '{self.path}'")

    def do_POST(self) -> None:
        """Handle incoming POST requests via error boundary."""
        self._handle_request(self.post_response)


def main(argv: list[str] | None = None) -> None:
    """Initialize state, validate arguments, and start HTTP server."""
    if argv is None:
        argv = sys.argv

    port = DEFAULT_PORT
    if len(argv) > 1:
        try:
            port = int(argv[1])
        except ValueError:
            raise SystemExit(f"port must be a whole number from 1 to 65535, got {argv[1]!r}") from None
        if not (1 <= port <= 65535):
            raise SystemExit(f"port must be a whole number from 1 to 65535, got {port}")

    try:
        load()
    except json.JSONDecodeError as err:
        raise SystemExit(f"gradebook.json exists but is not valid JSON: {err}") from err

    logger.info("gradebook on %d", port)
    http.server.HTTPServer(("", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
