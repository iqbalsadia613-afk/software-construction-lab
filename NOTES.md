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
