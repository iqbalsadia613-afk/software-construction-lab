# gradebook.py -- the department gradebook service
import datetime
import http.server
import json
import logging
import sys

from errors import ConflictError, NotFoundError, ValidationError
from models import parse_assessment, parse_mark, parse_student

DATA = "gradebook.json"
STATE = {"students": {}, "assessments": {}, "marks": []}

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


def load():
    global STATE
    try:
        with open(DATA, encoding="utf-8") as f:
            STATE = json.load(f)
    except FileNotFoundError:
        STATE = {"students": {}, "assessments": {}, "marks": []}


def save():
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(STATE, f, indent=2)


def pct(sid):
    total = 0.0
    got = 0.0
    for m in STATE["marks"]:
        if m["student"] == sid:
            a = STATE["assessments"].get(m["assessment"])
            if a:
                got += float(m["score"]) * float(a["weight"]) / float(a["total"])
                total += float(a["weight"])
    if total == 0:
        return "0"
    return str(round(got, 2))


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _handle_request(self, fn):
        try:
            status, body = fn()
        except ValidationError as err:
            status, body = 400, {"error": str(err)}
        except NotFoundError as err:
            status, body = 404, {"error": str(err)}
        except ConflictError as err:
            status, body = 409, {"error": str(err)}
        except Exception:
            logging.exception("Unexpected error handling request")
            status, body = 500, {"error": "internal error"}
        self._send(status, body)

    def get_response(self):
        if self.path == "/students":
            return 200, list(STATE["students"].values())
        if self.path.startswith("/students/"):
            parts = self.path.split("/")
            if len(parts) < 3 or not parts[2]:
                raise NotFoundError("student id required")
            sid = parts[2]
            if sid in STATE["students"]:
                s = dict(STATE["students"][sid])
                s["percentage"] = pct(sid)
                return 200, s
            raise NotFoundError(f"student '{sid}' not found")
        if self.path == "/assessments":
            return 200, list(STATE["assessments"].values())
        if self.path == "/report":
            out = []
            for sid in STATE["students"]:
                out.append({"id": sid, "name": STATE["students"][sid]["name"], "pct": pct(sid)})
            return 200, out
        raise NotFoundError(f"unknown route '{self.path}'")

    def do_GET(self):
        self._handle_request(self.get_response)

    def post_response(self):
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
        except Exception:
            raise ValidationError("body must be valid JSON") from None

        if not isinstance(payload, dict):
            raise ValidationError("body must be a JSON object")

        if self.path == "/students":
            student = parse_student(payload)
            if student.id in STATE["students"]:
                raise ConflictError(f"student '{student.id}' already exists")
            record = {
                "id": student.id,
                "name": student.name,
                "joined": str(datetime.datetime.now()),
            }
            STATE["students"][student.id] = record
            save()
            return 200, record

        if self.path == "/assessments":
            assessment = parse_assessment(payload)
            if assessment.id in STATE["assessments"]:
                raise ConflictError(f"assessment '{assessment.id}' already exists")
            record = {
                "id": assessment.id,
                "title": assessment.title,
                "weight": str(payload["weight"]),
                "total": str(payload["total"]),
            }
            STATE["assessments"][assessment.id] = record
            save()
            return 200, record

        if self.path == "/marks":
            mark = parse_mark(payload)
            if mark.student not in STATE["students"]:
                raise NotFoundError(f"student '{mark.student}' not found")
            if mark.assessment not in STATE["assessments"]:
                raise NotFoundError(f"assessment '{mark.assessment}' not found")
            assessment_data = STATE["assessments"][mark.assessment]
            assessment_total = float(assessment_data["total"])
            if mark.score > assessment_total:
                raise ValidationError(
                    f"'score' ({mark.score}) cannot be greater than assessment total ({assessment_total})"
                )

            record = {
                "student": mark.student,
                "assessment": mark.assessment,
                "score": str(payload["score"]),
                "at": str(datetime.datetime.now()),
            }
            STATE["marks"].append(record)
            save()
            logging.info("recorded mark for %s score %s", mark.student, mark.score)
            return 200, {"ok": True}

        raise NotFoundError(f"unknown route '{self.path}'")

    def do_POST(self):
        self._handle_request(self.post_response)


def main(argv=sys.argv):
    load()
    port = 8000
    if len(argv) > 1:
        port = int(argv[1])
    logging.info("gradebook on %d", port)
    http.server.HTTPServer(("", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
