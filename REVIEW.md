# Code Review: `ranking.py`

Reviewed against the three rules in Section 5 before merging into `main`:
- Rule 1: `top_student` returns the name with the highest percentage, even if that percentage is `0`.
- Rule 2: For an empty class, `top_student` and `class_average` raise `ValueError`.
- Rule 3: `honour_list` called without a list starts a new list every time.

## Review Comments

1. **`ranking.py:4` (`top_student`): `highest = 0.0` breaks when the top score is `0` (Rule 1).**
   Because `percentage > highest` compares against `0.0`, a student with `0.0` never passes `0.0 > 0.0`, so `best` stays `""` instead of returning that student's name. Also misses an empty-class check (Rule 2): returning `""` instead of raising `ValueError`. Raise `ValueError` when `marks` is empty and track the first entry or initialize `highest = float("-inf")`.

2. **`ranking.py:13` (`class_average`): empty `marks` raises `ZeroDivisionError` instead of `ValueError` (Rule 2).**
   `total / len(marks)` divides by zero when `marks` is empty (`{}`), violating Rule 2. Check `if not marks: raise ValueError("marks must not be empty")` before dividing.

3. **`ranking.py:20` (`honour_list`): mutable default argument `names: list[str] = []` leaks across calls (Rule 3).**
   Python evaluates default arguments once at function definition time, so calling `honour_list("Ayesha")` and later `honour_list("Bilal")` mutates the same list and returns `["Ayesha", "Bilal"]` instead of `["Bilal"]`. Change the signature to `names: list[str] | None = None` and initialize `if names is None: names = []` inside the function.

4. **Missing boundary tests in `tests/test_ranking.py`.**
   `test_normal_class` only tests positive non-zero scores, a non-empty dictionary, and a single call to `honour_list`. None of Rules 1, 2, or 3 are covered by tests yet.

## `ruff check .` Finding

Running `ruff check .` before any edits caught **1 of the 3 logic problems**:
- Caught: `B006 Do not use mutable data structures for argument defaults` on `ranking.py:20:47` (`names: list[str] = []`).
- Missed: Domain logic defects in `top_student` (`0%` score returning `""`, empty dict not raising `ValueError`) and `class_average` (`ZeroDivisionError` on empty dict) — static linters cannot know business rules without code review and tests.
