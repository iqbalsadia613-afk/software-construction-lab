# Lab 08 Notes: Legacy Code — Characterisation Tests and Seams

> **Scope Note:** `report.py` (from Lab 07) is outside today's task and remains unchanged.

## Task 3: `pct()` Dependency Inventory

Search command: `rg -n "pct\(" gradebook.py tests`

| Caller | Hidden dependency | Change needed |
| :--- | :--- | :--- |
| `gradebook.py:40` (`def pct(sid: str)`) | Reads module-level `STATE["marks"]` and `STATE["assessments"]` directly. | Change signature to `pct(state: dict[str, Any], sid: str) -> str` and read `state["marks"]` and `state["assessments"]`. |
| `gradebook.py:183` (`Handler._get`, `GET /students/<id>`) | Relies on `pct(sid)` reading module global `STATE`. | Pass `STATE` explicitly: `s["percentage"] = pct(STATE, sid)`. |
| `gradebook.py:191` (`Handler._get`, `GET /report`) | Relies on `pct(sid)` reading module global `STATE`. | Pass `STATE` explicitly: `"pct": pct(STATE, sid)`. |
| `tests/test_pct.py:34` (`test_pct_calculation_for_student`) | Uses `loaded` fixture, which monkeypatches `gradebook.STATE`. | Switch fixture from `loaded` to plain `state` and call `pct(state, "S1")`. |
| `tests/test_pct.py:46` (`test_mark_for_nonexistent_assessment_is_ignored`) | Uses `loaded` fixture, which monkeypatches `gradebook.STATE`. | Switch fixture from `loaded` to plain `state` and call `pct(state, "S1")`. |
| `tests/test_properties.py:30` (`test_pct_does_not_exceed_weight`) | Patches global via `unittest.mock.patch.object(gradebook, "STATE", state)`. | Remove `unittest.mock` / `patch.object` and call `gradebook.pct(state, "S1")` directly. |
