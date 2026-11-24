# Lab 06 Notes: Debugging, Bisecting, and Regression Testing

## Bug Tracking Table

| Bug | Cause | Fix | Test |
| :--- | :--- | :--- | :--- |
| **Bug A** | First bad commit identified via `git bisect`: `6f519c6` (*Replace split with removeprefix in _get*). Replacing `split("/")[2]` with `removeprefix("/students/")` left trailing slashes and query strings attached to the student ID (e.g. `'S1/'` or `'S1?format=json'`), causing lookup in `STATE["students"]` to fail with 404. | Parse `self.path` to strip any query parameters (`split("?")[0]`) and trim trailing slashes (`rstrip("/")`) after removing `/students/`, returning a clean student ID. | `tests/test_http.py::test_get_student_trailing_slash_and_query_string` (parametrized over `/students/S1`, `/students/S1/`, and `/students/S1?format=json`) |
| **Bug B** | Inspection via `breakpoint()` before `save()` showed `p list(state["assessments"])` already contained `'A3'`. In-memory state was mutated before disk persistence succeeded. When `save()` raised `OSError("disk full")`, the unpersisted assessment remained in memory, causing subsequent additions to falsely raise `ConflictError` ("already exists"). | Wrap `save()` in a `try...except` block; if `save()` raises, delete the added assessment from `state["assessments"]`, log a warning via `log.warning("could not save assessment %s; change rolled back", assessment.id)`, and re-raise the exception. | `tests/test_add_assessment.py::test_failed_save_leaves_no_trace` |
| **Bug C** | | | |
