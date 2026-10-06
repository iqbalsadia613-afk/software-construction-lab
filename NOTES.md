# Lab 03 Notes: Failing Well

## Task 2: Breaking the Service (Original Behavior)

### (a) Request: `GET /students/NOPE`
- **Command:**
  ```powershell
  curl.exe -i localhost:8000/students/NOPE
  ```
- **Result:**
  Status Code: `200 OK`
  Body: `{"error": "not found"}`
- **Server Output / Error:**
  No error logged on server; the server quietly returned HTTP 200 with an error object rather than returning the appropriate HTTP 404 Not Found status code.

---

### (b) Request: `POST /students` with body `5`
- **Command:**
  ```powershell
  curl.exe -i -X POST localhost:8000/students -d "@requests/body_5.json"
  ```
  *(Where `requests/body_5.json` contains `5`)*
- **Result:**
  No reply (`curl: (52) Empty reply from server`)
- **Server Output / Error:**
  Server crashed with an unhandled exception:
  ```text
  Traceback (most recent call last):
    ...
    File "gradebook.py", line 89, in do_POST
      if "id" not in d or d["id"] == "":
         ^^^^^^^^^^^^^
  TypeError: argument of type 'int' is not iterable
  ```
  The server assumed the JSON payload is always a dictionary/object without validating its type at the boundary.

---

### (c) Request: Create student S1, assessment A1, POST mark with score `"abc"`, then `GET /students/S1`
- **Commands:**
  ```powershell
  curl.exe -i -X POST localhost:8000/students -d "@requests/student.json"
  curl.exe -i -X POST localhost:8000/assessments -d "@requests/assessment.json"
  curl.exe -i -X POST localhost:8000/marks -d "@requests/mark_abc.json"
  curl.exe -i localhost:8000/students/S1
  ```
  *(Where `requests/mark_abc.json` contains `{"student": "S1", "assessment": "A1", "score": "abc"}`)*
- **Result:**
  - `POST /marks`: Status Code: `200 OK`, Body: `{"ok": true}`
  - `GET /students/S1`: No reply (`curl: (52) Empty reply from server`)
- **Server Output / Error:**
  The server accepted `"score": "abc"` without validation and saved it to state/disk. When `GET /students/S1` computed the percentage, the server crashed:
  ```text
  Traceback (most recent call last):
    ...
    File "gradebook.py", line 65, in do_GET
      s["percentage"] = pct(sid)
    File "gradebook.py", line 39, in pct
      got = got + float(m["score"]) * float(a["weight"]) / float(a["total"])
                  ^^^^^^^^^^^^^^^^^
  ValueError: could not convert string to float: 'abc'
  ```

---

### (d) Request: Stop service, delete `gradebook.json`, restart, create S1, assessment with total `"0"`, add mark, then `GET /report`
- **Commands:**
  ```powershell
  curl.exe -i -X POST localhost:8000/students -d "@requests/student.json"
  curl.exe -i -X POST localhost:8000/assessments -d "@requests/assessment_total_0.json"
  curl.exe -i -X POST localhost:8000/marks -d "@requests/mark.json"
  curl.exe -i localhost:8000/report
  ```
  *(Where `requests/assessment_total_0.json` contains `{"id": "A1", "title": "Quiz 1", "weight": "10", "total": "0"}`)*
- **Result:**
  - `POST /assessments`: Status Code: `200 OK`
  - `POST /marks`: Status Code: `200 OK`
  - `GET /report`: No reply (`curl: (52) Empty reply from server`)
- **Server Output / Error:**
  The server accepted `total: "0"` without verifying `total > 0`. On `GET /report`, calculating percentage triggered a crash:
  ```text
  Traceback (most recent call last):
    ...
    File "gradebook.py", line 74, in do_GET
      out.append({"id": sid, "name": STATE["students"][sid]["name"], "pct": pct(sid)})
    File "gradebook.py", line 39, in pct
      got = got + float(m["score"]) * float(a["weight"]) / float(a["total"])
                  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~
  ZeroDivisionError: float division by zero
  ```

---

### (e) Request: Delete `gradebook.json`, restart, POST mark for assessment that does not exist
- **Command:**
  ```powershell
  curl.exe -i -X POST localhost:8000/students -d "@requests/student.json"
  curl.exe -i -X POST localhost:8000/marks -d "@requests/mark_nonexistent_assessment.json"
  ```
  *(Where `requests/mark_nonexistent_assessment.json` contains `{"student": "S1", "assessment": "A999", "score": "10"}`)*
- **Result:**
  Status Code: `200 OK`
  Body: `{"ok": true}`
- **Server Output / Error:**
  The server silently accepted a mark referencing a non-existent assessment (`A999`). It did not validate foreign key / referential integrity. Later in `pct()`, `STATE["assessments"].get("A999")` returns `None`, silently ignoring the mark without any feedback.

---

### Why We Had to Delete `gradebook.json`
`gradebook.py` persists invalid state to `gradebook.json` using `save()`. When bad data (such as non-numeric scores or zero total) is saved, any subsequent run of the service loads `gradebook.json` back into memory at startup. Calling any endpoint that computes grades (such as `GET /students/S1` or `GET /report`) causes the service to immediately crash again due to persistent corrupt data. Deleting `gradebook.json` resets the state to an empty gradebook.

---

### Bare `except:` Clauses Reported by `ruff check .`
Running `ruff check .` on the initial `gradebook.py` identified 3 bare `except:` statements (error code `E722: Do not use bare except`):
- **Line 19**: Inside `load()`:
  ```python
  except:
      STATE = {"students": {}, "assessments": {}, "marks": []}
  ```
  Swallows all errors when loading the file (including syntax errors, permission errors, and corrupted JSON) and silently resets state.
- **Line 28**: Inside `save()`:
  ```python
  except:
      pass
  ```
  Silently suppresses all errors when writing data to disk (disk full, permissions, serialization bugs).
- **Line 84**: Inside `do_POST()`:
  ```python
  except:
      self._send(200, {"error": "bad json"})
  ```
  Catches any error parsing JSON, but returns HTTP 200 OK instead of HTTP 400 Bad Request.

---

## Task 8: Repeating Task 2 Requests on Fixed Service

After implementing the validation boundary, typed frozen dataclasses, specific error handling, and the central HTTP error boundary, the Task 2 requests were repeated against the updated service:

### (a) Request: `GET /students/NOPE`
- **Command:**
  ```powershell
  curl.exe -i localhost:8000/students/NOPE
  ```
- **Result:**
  - Status Code: `404 Not Found`
  - Body: `{"error": "student 'NOPE' not found"}`
- **Server Output / Behavior:**
  Properly intercepted by `NotFoundError` and mapped by the error boundary to HTTP 404.

---

### (b) Request: `POST /students` with body `5`
- **Command:**
  ```powershell
  curl.exe -i -X POST localhost:8000/students -d "@requests/body_5.json"
  ```
- **Result:**
  - Status Code: `400 Bad Request`
  - Body: `{"error": "body must be a JSON object"}`
- **Server Output / Behavior:**
  The input validation boundary rejected the non-dict JSON body immediately. The server remained stable and responsive with no crash.

---

### (c) Request: Create student S1, assessment A1, POST mark with score `"abc"`, then `GET /students/S1`
- **Commands:**
  ```powershell
  curl.exe -i -X POST localhost:8000/students -d "@requests/student.json"
  curl.exe -i -X POST localhost:8000/assessments -d "@requests/assessment.json"
  curl.exe -i -X POST localhost:8000/marks -d "@requests/mark_abc.json"
  curl.exe -i localhost:8000/students/S1
  ```
- **Result:**
  - `POST /marks`: `400 Bad Request`, Body: `{"error": "'score' must be a valid number, got 'abc'"}`
  - `GET /students/S1`: `200 OK`, Body: `{"id": "S1", "name": "Ayesha", "joined": "...", "percentage": "0"}`
- **Server Output / Behavior:**
  The invalid mark was rejected at the boundary and never persisted to memory or `gradebook.json`. The subsequent `GET /students/S1` succeeded cleanly without any crash.

---

### (d) Request: POST assessment with total `"0"`
- **Command:**
  ```powershell
  curl.exe -i -X POST localhost:8000/assessments -d "@requests/assessment_total_0.json"
  ```
- **Result:**
  - Status Code: `400 Bad Request`
  - Body: `{"error": "'total' must be above 0"}`
- **Server Output / Behavior:**
  `Assessment.__post_init__` and `parse_assessment` rejected `total <= 0` with a clear `ValidationError`, preventing potential division by zero.

---

### (e) Request: POST mark for nonexistent assessment
- **Command:**
  ```powershell
  curl.exe -i -X POST localhost:8000/marks -d "@requests/mark_nonexistent_assessment.json"
  ```
- **Result:**
  - Status Code: `404 Not Found`
  - Body: `{"error": "assessment 'A999' not found"}`
- **Server Output / Behavior:**
  Foreign key referential integrity was validated before saving. A nonexistent assessment ID raised `NotFoundError`, mapped to HTTP 404.
