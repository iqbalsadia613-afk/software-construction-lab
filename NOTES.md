# Lab 07 Notes: Code Smells and Refactoring

## Code Smells Found in `report.py` (`build_report`)

| Smell | Where | Refactoring |
| :--- | :--- | :--- |
| **Unclear names** | `build_report` (lines 5–31): single-letter and cryptic variable names `r`, `t`, `g`, `m`, `sum_all`, `avg`, `ag`, `text` force the reader to guess their meaning. | **Rename Variable**: rename to `student`, `score`, `grade`, `mark`, `total_score`, `average`, `average_grade`, and `report`. |
| **Long function** | `build_report` (lines 4–32): performs weighted score calculation, letter grade classification, per-student line formatting, and class average aggregation all in one function. | **Extract Function**: move weighted mark summation into `weighted_score(marks)` and grade lookup into `letter_grade(score)`. |
| **Duplicate code** | `build_report` (lines 11–18 and lines 23–30): the identical `if / elif / else` chain mapping a numeric score to a letter grade (`A`, `B`, `C`, `F`) appears twice — once for each student and once for the class average. | **Extract Function**: extract `letter_grade(score)` and call it in both places. |
| **Magic numbers** | `build_report` (lines 11, 13, 15 and lines 23, 25, 27): bare numeric thresholds `85`, `70`, and `50` appear directly in conditionals with no self-documenting names. | **Named Constant**: define `GRADE_A = 85`, `GRADE_B = 70`, and `GRADE_C = 50` at module level and reference them in `letter_grade`. |
| **Verbose string concatenation** | `build_report` (lines 19 and 31): manual `+` concatenation with `str(round(...))` obscures the output line format. | **Use f-strings**: replace manual `+` chains with concise f-strings for student rows and the class average line. |
