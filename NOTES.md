# Lab 09 Notes: SOLID Principles in Python

## Task 2: The Four Jobs `export_report` Originally Did

1. **Format selection and validation:** Inspecting `fmt` (`"csv"` vs `"json"`) and raising `ValueError(f"unknown format: {fmt}")` for unsupported formats.
2. **CSV serialization:** Building the `"id,name,percentage"` header and joining comma-separated student lines into a CSV string.
3. **JSON serialization:** Converting the `rows` list into pretty-printed JSON text via `json.dumps(rows, indent=2)`.
4. **File I/O persistence:** Opening `path` on disk with UTF-8 encoding and writing the rendered text to the file.

---

## Task 6(a): SOLID Principle Used in Tasks 2 to 5

| Task | SOLID Principle | How It Was Applied |
| :--- | :--- | :--- |
| **Task 2** | **Single Responsibility (S)** | Split CSV formatting (`to_csv`) and JSON formatting (`to_json`) out of `export_report`, giving each function one clear job and one reason to change. |
| **Task 3** | **Open/Closed (O)** | Replaced the `if/elif` dispatch chain with the `FORMATTERS` dictionary and `render(rows, fmt)` lookup so new formats can be registered without editing existing dispatch logic. |
| **Task 4** | **Open/Closed (O)** *(demonstrated)* | Added the `"text"` format by inserting `to_text(rows)` and one dictionary entry (`"text": to_text`) — `git diff --stat export.py` confirmed 7 insertions and 0 deletions. |
| **Task 5** | **Dependency Inversion (D)** | Extracted `write_file(path, text)` and injected `write: Writer = write_file` into `export_report`, allowing unit tests to supply an in-memory fake writer without touching the filesystem. |

---

## Task 6(b): Why We Did Not Create an Abstract `Formatter` Class Hierarchy

Python treats functions as first-class objects and relies on duck typing, so a plain function matching `(rows) -> str` already defines the formatter contract without an abstract base class. Creating an abstract `Formatter` class with one stateless subclass per format (`CsvFormatter`, `JsonFormatter`, `TextFormatter`) would add boilerplate, extra indirection, and single-method classes with no state — a classic sign of over-engineering. Stopping at a dictionary of functions achieves the exact same Open/Closed flexibility with minimal, readable code.


---

# Lab 10 notes

## Task 4: Bisect Result (`attendance.py`)
- **First bad commit:** `42af56b8ea14f084932c734eeac0065ca9c74164` (`42af56b`) — `Tidy can_sit_exam`
- **Bug introduced:** Changed `percent >= MINIMUM` to `percent > MINIMUM`, rejecting a student with exactly `75`% attendance.

## Task 6: Questions & Answers

### (a) How is `merge` different from `rebase`?
Both combine work from two branches, but `merge` keeps the original commit history of both lines intact and creates a new merge commit (resulting in a branching graph), whereas `rebase` replays your branch's commits one by one on top of the latest target branch so the history becomes a clean straight line with new commit hashes.

### (b) Why must you not rebase pushed commits?
Rebasing rewrites commit history by creating brand-new commit objects with new hashes and discarding the old ones. If those commits were already pushed and pulled by teammates, their local history will diverge from the rewritten remote branch, causing duplicate commits, painful merge conflicts, and history mismatches.

### (c) Why did the given test of `ranking.py` pass although the code had problems?
`test_normal_class` only checked the happy path: two students with positive scores (`84.0` and `40.0`), a non-empty class, and a single call to `honour_list("Ayesha")`. It never tested edge cases like a `0.0` top score (Rule 1), an empty `{}` dictionary (Rule 2), or calling `honour_list` a second time without a list (Rule 3), demonstrating that passing tests only prove the tested cases work.
