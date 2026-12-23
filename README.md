# gradebook-service

[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/pytest-74%20passed-2ea44f)](./tests)
[![Ruff](https://img.shields.io/badge/lint-ruff-261230?logo=ruff)](https://docs.astral.sh/ruff/)
[![Mypy](https://img.shields.io/badge/types-mypy%20strict-blue)](https://mypy-lang.org/)

A zero-framework Python HTTP service and domain library for managing department students, assessments, marks, attendance eligibility, rankings, and multi-format grade reports.

Built iteratively across **Software Construction & Development** (Labs 3–10) to demonstrate typed domain modeling, test-driven development (TDD), property-based testing, systematic debugging (`git bisect`, `pdb`, tracebacks), refactoring, legacy seams, SOLID design, and Git code review workflows.

---

## Features

- **Pure-Stdlib HTTP JSON API** (`http.server`) with centralized exception-to-HTTP boundary mapping (`400`, `404`, `409`, `500`).
- **Validated Domain Models** (`models.py`) using immutable frozen `@dataclass` types (`Student`, `Assessment`, `Mark`) with strict boundary checks (`NaN`/`Inf` rejection, whitespace stripping, score bounds).
- **Business Rules & Atomic Rollback** (`rules.py`, `gradebook.py`):
  - Assessment weights are capped at `100.0` (with floating-point tolerance `1e-9`).
  - Failed disk writes roll back in-memory state and log a warning so failed saves leave no trace.
  - Recording a mark for an existing `(student, assessment)` pair updates the entry without duplicating scores.
- **Decoupled Percentage & Report Engines** (`gradebook.py`, `report.py`, `export.py`):
  - `pct(state, sid)` takes explicit state instead of reading module globals.
  - `export_report(rows, fmt, path, write=write_file)` supports `csv`, `json`, and `text` via a strategy dictionary (`FORMATTERS`) and an injectable writer dependency.
- **Academic Utility Modules** (`result.py`, `attendance.py`, `ranking.py`) with edge-case handling for zero scores, empty classes, and mutable default prevention.

---

## Project Structure

```text
gradebook-service/
├── gradebook.py          # HTTP server, handlers, persistence (load/save), pct(), add_mark(), add_assessment()
├── models.py             # Frozen dataclasses (Student, Assessment, Mark) & input parsers
├── rules.py              # Weight cap validation (MAX_TOTAL_WEIGHT = 100.0)
├── errors.py             # GradebookError, ValidationError, NotFoundError, ConflictError
├── report.py             # Refactored student & class-average text report builder
├── export.py             # SOLID report exporter (CSV, JSON, plain text) with injectable writer
├── result.py             # Letter grading (A/B/C/F), pass mark check, and capped bonus helper
├── attendance.py         # Minimum 75% exam eligibility & classes-needed calculation
├── ranking.py            # Top student, class average, and honour list utilities
├── requests/             # Sample JSON payloads for manual HTTP testing
├── tools/
│   └── check_trailing_slash.py   # Regression/bisect probe for GET /students/<id>/
├── tests/                # 74 unit, boundary, property-based (Hypothesis), and HTTP integration tests
│   ├── conftest.py
│   ├── test_add_assessment.py
│   ├── test_add_mark.py
│   ├── test_attendance.py
│   ├── test_boundaries.py
│   ├── test_export.py
│   ├── test_http.py
│   ├── test_models.py
│   ├── test_pct.py
│   ├── test_properties.py
│   ├── test_ranking.py
│   ├── test_report.py
│   ├── test_result.py
│   ├── test_rules.py
│   └── test_storage.py
├── NOTES.md              # Engineering notes across labs (coverage, bugs, smells, seams, SOLID, Git Q&A)
├── REVIEW.md             # Code review findings for AI-generated ranking.py
├── AI-USAGE.md           # Transparent AI assistant usage log (Labs 7–10)
├── pytest.ini
└── requirements.txt
```

---

## Quick Start

### 1. Set up environment

```bash
git clone https://github.com/jamalsherazi07-commits/gradebook-service.git
cd gradebook-service

python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Run the HTTP server

```bash
python gradebook.py          # Starts on DEFAULT_PORT = 8000 (persists to gradebook.json)
python gradebook.py 9000     # Optional custom port (1..65535)
```

---

## HTTP API Reference

| Method | Endpoint | Description | Success | Error Codes |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/students` | List all registered students | `200 OK` | — |
| `GET` | `/students/<id>` | Get student record + computed `percentage` (ignores trailing `/` & query strings) | `200 OK` | `404` |
| `GET` | `/assessments` | List all configured assessments | `200 OK` | — |
| `GET` | `/report` | List student summaries (`id`, `name`, `pct`) in insertion order | `200 OK` | — |
| `POST` | `/students` | Register a student (`id`, `name`) | `200 OK` | `400`, `409` |
| `POST` | `/assessments` | Create an assessment (`id`, `title`, `weight`, `total`) | `200 OK` | `400`, `409` |
| `POST` | `/marks` | Record or update a student's mark (`student`, `assessment`, `score`) | `200 OK` | `400`, `404` |

### Error Mapping

- **`400 Bad Request`** (`ValidationError`) — missing `Content-Length`, invalid UTF-8 / malformed JSON, missing fields, negative scores, or total assessment weights exceeding `100`.
- **`404 Not Found`** (`NotFoundError`) — unknown route, nonexistent student, or nonexistent assessment.
- **`409 Conflict`** (`ConflictError`) — duplicate student or assessment ID.
- **`500 Internal Server Error`** — unexpected server failure (logged with traceback).

### Example `curl` Session

```bash
curl -X POST localhost:8000/students    -d '{"id":"S1","name":"Ayesha"}'
curl -X POST localhost:8000/assessments -d '{"id":"A1","title":"Quiz 1","weight":"10","total":"20"}'
curl -X POST localhost:8000/marks       -d '{"student":"S1","assessment":"A1","score":"15"}'

curl localhost:8000/students/S1
curl localhost:8000/report
```

Sample JSON request files are also included under [`requests/`](./requests).

---

## Quality Checks & Testing

All tests, lint checks, and static type checks pass cleanly on `main`:

```bash
pytest                  # Run all 74 unit, boundary, Hypothesis property, and HTTP tests
ruff check .            # Check code style, imports, and bugbear lint rules
mypy .                  # Run strict static type checking across source and tests
```

---

## Engineering Progression (Branches & Docs)

| Lab / Branch | Focus | Key Artifacts |
| :--- | :--- | :--- |
| **Labs 3–5** (`main`) | API boundaries, strict models, TDD weight rules, Hypothesis testing | `models.py`, `rules.py`, `errors.py`, `tests/test_boundaries.py`, `tests/test_properties.py` |
| **Lab 6** (`bug-hunt`) | Methodical debugging (`git bisect`, `pdb`, tracebacks) & regression tests | `tests/test_http.py`, `tests/test_add_assessment.py`, `tools/check_trailing_slash.py` |
| **Lab 7** (`refactor`) | Code smells & behavior-preserving refactoring | `report.py`, `tests/test_report.py`, `AI-USAGE.md` |
| **Lab 8** (`legacy-seams`) | HTTP characterisation tests & breaking global `STATE` in `pct()` | `tests/test_http.py`, `tests/test_pct.py`, `tests/test_properties.py` |
| **Lab 9** (`solid`) | Single Responsibility, Open/Closed (`FORMATTERS`), Dependency Inversion | `export.py`, `tests/test_export.py` |
| **Lab 10** (`main`) | Small commits, merge conflict resolution, rebasing, `git bisect`, AI code review | `result.py`, `attendance.py`, `ranking.py`, `REVIEW.md`, `NOTES.md` |
