# Issue 2781 live research, 2026-12-04

Disposition: executed. Planning Readiness: Ready.
Evidence: docs/reference/research/issue-2781-live-2026-12-04.md (per-criterion table, scripts, raw outputs).
Key finding: live gap check on ZF-2025-0031 contradicts the spec because two model-readable files outside the seed (ids d78aded7c24a, 6616033a6c34) sit on the case; scripts/demo/check_demo_baseline.py reads only the checklist and passes.
Wow figure has two definitions (spec stalled N 71, X 39; check overdue handoffs N 4, X 3). Recorded, not changed.
Tier: focused (scripts/demo only; no src change).
