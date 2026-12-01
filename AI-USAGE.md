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
