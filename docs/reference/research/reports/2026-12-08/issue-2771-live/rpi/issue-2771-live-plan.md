# Plan: issue 2771 live (2026-12-08)
1. Add the three-part instruction to the model prompt in Store.ai_run (src/core store.py) and assert it in test_resident_email_draft.py.
2. Run focused tests, mypy, ruff.
3. Live proof results already recorded (live-reproof.json): defect observed on ZF-2025-0150 (no contractor paragraph).
4. Write research note, changes record with per-criterion table, README index and log entries; commit locally.
Not deployed (no production changes authorised); live effect of the prompt fix stays unproven.
