# Lab 06 Notes: Debugging, Bisecting, and Regression Testing

## Bug Tracking Table

| Bug | Cause | Fix | Test |
| :--- | :--- | :--- | :--- |
| **Bug A** | First bad commit identified via `git bisect`: `6f519c6` (*Replace split with removeprefix in _get*). Replacing `split("/")[2]` with `removeprefix("/students/")` left trailing slashes and query strings attached to the student ID (e.g. `'S1/'` or `'S1?format=json'`), causing lookup in `STATE["students"]` to fail with 404. | Parse `self.path` to strip any query parameters (`split("?")[0]`) and trim trailing slashes (`rstrip("/")`) after removing `/students/`, returning a clean student ID. | `tests/test_http.py::test_get_student_trailing_slash_and_query_string` (parametrized over `/students/S1`, `/students/S1/`, and `/students/S1?format=json`) |
| **Bug B** | | | |
| **Bug C** | | | |
