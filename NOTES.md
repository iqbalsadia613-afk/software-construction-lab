# Lab 08 Notes: Legacy Code — Characterisation Tests and Seams

> **Scope Note:** `report.py` (from Lab 07) is outside today's task and remains unchanged.

## Task 2: Observed HTTP `/report` Characterisation Response

With students inserted as `S2` (`Bilal`) then `S1` (`Ayesha`), assessment `A1` (`weight=10`, `total=20`), and one mark for `S2` (`score=15`), `GET /report` returns HTTP `200` with JSON body:

```json
[
  {"id": "S2", "name": "Bilal", "pct": "7.5"},
  {"id": "S1", "name": "Ayesha", "pct": "0"}
]
```

This response remained identical before and after refactoring `pct()` to accept an explicit `state` parameter.

---

## Task 3 & Task 4: `pct()` Dependency Inventory & Callers Updated

Search command: `rg -n "pct\(" gradebook.py tests`

| Caller | Hidden dependency | Change needed & applied |
| :--- | :--- | :--- |
| `gradebook.py:40` (`def pct`) | Read module-level `STATE["marks"]` and `STATE["assessments"]` directly. | Changed signature to `pct(state: dict[str, Any], sid: str) -> str` and read `state["marks"]` / `state["assessments"]`. |
| `gradebook.py:183` (`Handler._get`, `GET /students/<id>`) | Relied on `pct(sid)` reading global `STATE`. | Updated to `s["percentage"] = pct(STATE, sid)`. |
| `gradebook.py:191` (`Handler._get`, `GET /report`) | Relied on `pct(sid)` reading global `STATE`. | Updated to `"pct": pct(STATE, sid)`. |
| `tests/test_pct.py` (`test_pct_calculation_for_student`, `test_mark_for_nonexistent_assessment_is_ignored`) | Used `loaded` fixture, which monkeypatched `gradebook.STATE`. | Replaced `loaded` with plain local `state` fixture and called `pct(state, "S1")`. |
| `tests/test_properties.py` (`test_pct_does_not_exceed_weight`) | Patched global via `unittest.mock.patch.object(gradebook, "STATE", state)`. | Removed `unittest.mock` / `patch.object` and called `gradebook.pct(state, "S1")` directly. |

---

## Task 5: Policy Behaviour to Address Separately

- **Inconsistent zero formatting (`"0"` vs `"0.0"`):** Currently `pct()` returns the string `"0"` when a student has no marks (`total == 0`), whereas a student with a recorded score of `0` receives `"0.0"` (from `str(round(got, 2))`). Normalizing numeric formatting (or returning a float/consistent decimal representation) should be handled in a separate, explicitly approved contract change rather than mixed into this seam refactoring.
