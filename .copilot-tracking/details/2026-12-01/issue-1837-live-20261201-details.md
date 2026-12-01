# Issue 1837 details, 2026-12-01

Phase 1: seed a priority proposal, read its challenge target for ZF-1, drop ZF-2 from the proposal `case_ids` and `final_items`, POST the challenge to `/api/cases/ZF-2/resident` and assert status >= 400, with ZF-1 and ZF-2 case detail unchanged. Control: with ZF-2 in scope the same POST returns 200 (observed in the first draft).
