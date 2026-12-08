# Lab 09 Notes: SOLID Principles in Python

## Task 2: The Four Jobs `export_report` Originally Did

1. **Format selection and validation:** Inspecting `fmt` (`"csv"` vs `"json"`) and raising `ValueError(f"unknown format: {fmt}")` for unsupported formats.
2. **CSV serialization:** Building the `"id,name,percentage"` header and joining comma-separated student lines into a CSV string.
3. **JSON serialization:** Converting the `rows` list into pretty-printed JSON text via `json.dumps(rows, indent=2)`.
4. **File I/O persistence:** Opening `path` on disk with UTF-8 encoding and writing the rendered text to the file.
