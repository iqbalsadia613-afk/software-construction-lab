# Lab 04 Notes: Unit Testing with pytest and Test Doubles

## Task 8: Proving Tests Can Fail

### Failure Summary Line
```text
======================== 4 failed, 24 passed in 0.17s =========================
```

*(When changing `/` to `*` in `pct()`, four tests in `tests/test_pct.py` failed with assertion errors, proving the test suite actively catches calculation regressions).*

---

## Questions & Answers

### 1. Which test uses a stub, which a fake, and which a mock?
- **Stub:** `tests/test_add_mark.py` uses `stub_clock` (a clock function returning a fixed string `"2026-10-12 09:00:00"`) to supply a canned response in place of the real system clock.
- **Fake:** `tests/test_add_mark.py` (along with `tests/test_pct.py`) uses the `state` fixture, which is a working, in-memory dictionary substitute for the gradebook state rather than reading/writing disk storage.
- **Mock:** `tests/test_add_mark.py` uses `Mock()` in place of `save` to observe and verify interaction behavior (`assert_called_once_with()` on success, `assert_not_called()` on failure).

### 2. Why did you not mock `pct()`?
`pct()` is plain internal logic without external side effects; mocking your own pure computation would test nothing meaningful, whereas calling it directly tests actual business calculation correctness.

### 3. Why did you not mock the file in Task 5?
`tmp_path` provides a fast, isolated real filesystem folder for each test, allowing real JSON encoding, parsing, and file I/O behavior to be verified without mocking and without contaminating the project workspace.
