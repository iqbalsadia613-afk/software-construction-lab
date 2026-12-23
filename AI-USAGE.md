# AI Usage Declaration — Lab 08

## What AI generated
- Scaffolded the `Lab 8` workspace from the latest `main` branch of `gradebook-service`.
- Assisted in writing the HTTP characterisation test `test_report_lists_students_and_percentages_in_insertion_order` in `tests/test_http.py`.
- Assisted in tracing every `pct(` caller across `gradebook.py` and `tests/` and documenting the dependency table in `NOTES.md`.
- Assisted in refactoring `pct(sid)` to `pct(state: dict[str, Any], sid: str) -> str`, updating all production callers (`Handler._get`) and test callers (`tests/test_pct.py`, `tests/test_properties.py`), and adding the state-isolation proof test.
- Generated the Lab 08 markdown/Word report and terminal screenshots locally outside the git repository.

## What I checked
- Ran `pytest -q` before making any code changes (56 passed) and after every single commit.
- Verified the new `GET /report` characterisation test passed BEFORE touching `gradebook.py` and continued to pass unchanged after introducing the `state` seam.
- Observed the new explicit-state test fail with `TypeError` before changing `pct()`'s signature, confirming test-first discipline.
- Checked `rg -n "pct\(" gradebook.py tests` (and `Select-String`) to confirm zero callers still relied on implicit `gradebook.STATE`.
- Ran `pytest -q`, `ruff check .`, and `mypy gradebook.py` to confirm full lint, type, and functional cleanliness.

## What I rejected and why
- Rejected changing the percentage formula or normalizing `"0"` vs `"0.0"` return values during the seam refactoring; those policy questions were logged in `NOTES.md` instead of mixing behaviour changes into a structural dependency change.
- Rejected keeping `unittest.mock.patch.object(gradebook, "STATE", state)` in `tests/test_properties.py` or `loaded` in `tests/test_pct.py`, because removing global patching is the entire purpose of introducing the explicit `state` parameter seam.
- Rejected modifying `report.py` since Lab 08 explicitly scopes it outside today's task.


---

# Lab 9

## What AI generated
- Scaffolded the `Lab 9` workspace from the latest `main` branch and created the starter `export.py` and `tests/test_export.py`.
- Assisted in analyzing the four responsibilities of `export_report` in `NOTES.md` and refactoring step-by-step using SOLID principles: Single Responsibility (`to_csv`, `to_json`), Open/Closed (`FORMATTERS` dictionary and `render`), adding `to_text` with insertions-only diff, and Dependency Inversion (`write_file` default parameter + fake-writer unit tests).
- Generated the Lab 9 markdown/Word report and evidence screenshots locally outside the git repository.

## What I checked
- Ran `pytest` after every single task (all existing tests plus new export tests green at every commit) without modifying the three original tests in `tests/test_export.py`.
- Verified `test_text_export` failed first (`ValueError: unknown format: text`) before adding `to_text`.
- Ran `git diff --stat export.py` in Task 4 and confirmed it showed **only insertions and zero deletions**.
- Ran `pytest`, `ruff check .`, and `mypy export.py tests` to ensure full lint and type-check cleanliness.

## What I rejected and why
- Rejected introducing an abstract base class `Formatter(ABC)` with one subclass per format (`CsvFormatter`, `JsonFormatter`, `TextFormatter`), because Python supports first-class functions and duck typing; classes with a single stateless method add boilerplate without benefit.
- Rejected pre-adding unrequested formats (such as XML or YAML) to stay faithful to "Knowing When to Stop".


---

# Lab 10

## What AI generated
- An AI coding assistant ran the Git workflow for this lab: small commits on `small-commits`, the docstring conflict between `docs` and `main`, the `bonus` rebase, the `git bisect` search on the `history` branch, and the review of `ranking.py`.
- It drafted the extra tests (letter boundaries, `passed`, `add_bonus`, attendance at 75 / 74.9, and three failing tests for `ranking.py`), the fixes in `result.py`, `attendance.py` and `ranking.py`, the comments in `REVIEW.md`, and the answers in `NOTES.md`.
- Note: `ranking.py` itself was given in the lab handout as code "written by an AI assistant"; reviewing it was the point of Task 5.

## What I checked
- `pytest` was run before every commit; each new test for a bug was run first and seen to fail before the fix.
- `git bisect run` was used to find the bad commit instead of reading `make_history.py`; `make_history.py` was never committed and was deleted afterwards.
- The conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`) were checked to be fully removed from `result.py` before `git commit --no-edit`.
- Only unpushed commits (the local `bonus` branch) were rebased.
- `pytest`, `ruff check .` and `mypy result.py attendance.py ranking.py tests` were all clean at the end.

## What I rejected and why
- Rejected deleting or weakening the given `test_normal_class` in `tests/test_ranking.py`; new tests were added next to it instead.
- Rejected rewriting `ranking.py` in one large change; each review problem got its own failing test and its own commit.
- Rejected changing the letter-grade thresholds or the attendance rule (75 % is enough) while refactoring; only the bug found by bisect was fixed.
