# Lab 05 Notes: Test-Driven Development and Boundary Cases

## Task 1: Baseline Coverage Report
- **Total Coverage:** 53%
- **File with Lowest Coverage:** `gradebook.py` (35% coverage)

### Baseline Coverage Output:
```text
Name           Stmts   Miss Branch BrPart  Cover   Missing
----------------------------------------------------------
errors.py          4      0      0      0   100%
gradebook.py     153     96     52      2    35%   42->41, 54, 93-98, 102-113, 117-136, 140, 144-196, 200, 205-223, 227
models.py         99     19     54     13    76%   17-20, 34, 36, 38, 53, 55, 84, 87, 100-102, 110, 112, 114, 130, 132
----------------------------------------------------------
TOTAL            256    115    106     15    53%
```

---

## Task 2: TDD Cycles for `ensure_weight_fits`

### Cycle 1 Failure Message:
```text
ImportError while importing test module 'tests/test_rules.py'.
ModuleNotFoundError: No module named 'rules'
```

### Cycle 2 Failure Message:
```text
FAILED tests/test_rules.py::test_exceeding_weight_raises_validation_error
Failed: DID NOT RAISE ValidationError
```

### Cycle 3 Status:
- **Did Cycle 3 fail first?** No, Cycle 3 did not fail first. The condition `sum(existing_weights) + new_weight > 100` evaluated `60 + 40 > 100` to `False`, so total weights of exactly 100 were already permitted without modification.

### Cycle 4 Failure Message:
```text
FAILED tests/test_rules.py::test_floating_point_weights_summing_to_100_fits
errors.ValidationError: Total weight cannot exceed 100
```
*(Explanation: Python evaluated `sum([9.3, 27.3, 33.7]) + 29.7` to `100.00000000000001`, which strictly exceeded 100 until introducing a tolerance of `1e-9`).*

---

## Task 5: Coverage Analysis and Quality Limitations

### Updated Coverage Report:
- **New Total Coverage:** 56%

```text
Name           Stmts   Miss Branch BrPart  Cover   Missing
----------------------------------------------------------
errors.py          4      0      0      0   100%
gradebook.py     159     92     52      2    39%   43->42, 55, 115-120, 124-135, 139-158, 162, 166-209, 213, 218-236, 240
models.py         99     19     54     13    76%   17-20, 34, 36, 38, 53, 55, 84, 87, 100-102, 110, 112, 114, 130, 132
rules.py           7      0      2      0   100%
----------------------------------------------------------
TOTAL            269    111    108     15    56%
```

### What Coverage Told Us vs What It Could Not Tell Us:
Coverage told us precisely which statements and decision branches were executed while the test suite ran, highlighting untouched code paths.
Coverage could not tell us whether our tests verified meaningful behavior or asserted functional correctness, demonstrated when an assertion-free test produced high line coverage while remaining oblivious to intentional arithmetic mutations.

### Untested Function in `gradebook.py`:
- Function: `now()` (and `Handler.get_response` / `Handler.post_response`) has no direct unit test.

---

## Task 6: Boundary Testing and Off-By-One Mutation

### Failing Boundary Test Name upon Changing `>` to `>=`:
- **Failing Test:** `tests/test_boundaries.py::test_add_mark_accepted_score_boundaries[20.0]`

### Failure Details:
```text
FAILED tests/test_boundaries.py::test_add_mark_accepted_score_boundaries[20.0]
errors.ValidationError: 'score' (20.0) cannot be greater than assessment total (20.0)
```
*(When changing `mark.score > assessment_total` to `>= assessment_total`, a valid boundary score matching the total exactly [20.0 out of 20.0] was erroneously rejected with ValidationError, demonstrating that tests at the exact boundary effectively catch off-by-one errors).*

---

## Task 7: Hypothesis Property-Based Testing Defect Discovery

### Failing Counterexample Found by Hypothesis:
```text
Failing test case: test_pct_does_not_exceed_weight(
    scores=[1, 20],
)
AssertionError: assert 10.5 <= 10
```

### Defect Explanation (Two Lines):
`add_mark` appends duplicate marks for the same student and assessment to state rather than replacing the existing mark.
When `pct()` computes the total percentage earned, it sums all scores across every duplicate mark, allowing the earned score to exceed the assessment's maximum weight limit.

---

## Task 8: Fix Defect Test-First and Final Verification

### Defect Resolution:
1. Added unit test in `tests/test_add_mark.py` verifying that when a student receives a second mark for the same assessment (e.g. scores 5 and 18), the previous mark is replaced, resulting in exactly one mark with score 18.
2. Modified `add_mark` to filter out and remove any prior mark for the given student and assessment prior to appending the new mark record.
3. Removed the `@pytest.mark.xfail(strict=True)` decorator from `tests/test_properties.py`. All hypothesis property tests now pass cleanly.

### Final Coverage Report:
- **Final Total Coverage:** 57%

```text
Name           Stmts   Miss Branch BrPart  Cover   Missing
----------------------------------------------------------
errors.py          4      0      0      0   100%
gradebook.py     160     92     52      2    40%   43->42, 55, 121-126, 130-141, 145-164, 168, 172-215, 219, 224-242, 246
models.py         99     18     54     12    78%   17-20, 34, 36, 53, 55, 84, 87, 100-102, 110, 112, 114, 130, 132
rules.py           7      0      2      0   100%
----------------------------------------------------------
TOTAL            270    110    108     14    57%
```
