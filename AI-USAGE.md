# AI Usage Declaration — Lab 07

## What AI generated
- Scaffolded the `Lab 7` workspace from the Lab 6 `gradebook-service` repository and verified the initial `report.py` and `tests/test_report.py` helper files.
- Assisted with drafting the code smells analysis table in `NOTES.md` (identifying unclear names, long function, duplicate grading logic, and magic numbers).
- Assisted with applying each incremental refactoring step in `report.py`: renaming variables, extracting `weighted_score(marks)`, extracting `letter_grade(score)` with named grade boundary constants (`GRADE_A`, `GRADE_B`, `GRADE_C`), and converting string concatenations to f-strings.
- Generated the Lab 07 markdown and Word report documentation with terminal evidence screenshots.

## What I checked
- Verified that `pytest` passed (56/56 tests green) before starting and after every single refactoring commit.
- Checked `git log --oneline -- tests/test_report.py` to confirm the test file was never modified after its initial commit.
- Ran `ruff check .` and `mypy report.py` to confirm zero lint warnings and full static type safety.
- Reviewed every commit diff in `report.py` to ensure behavior remained strictly identical across all boundary cases (85, 84, 70, 69, 50, 49, empty rows, and students without marks).

## What I rejected and why
- Rejected combining multiple refactorings (such as renaming variables and extracting functions) into a single commit; enforced strict one-change-per-commit discipline per the Rule of Refactoring.
- Rejected adding extra abstraction classes or changing the public signature of `build_report(rows)` because it would over-engineer a small reporting module and risk breaking caller expectations.
- Rejected altering or reformatting `tests/test_report.py` after the initial commit so the characterization test suite remained an untouched safety net.
