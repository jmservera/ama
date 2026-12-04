---
title: Issue 2773 r2 changes
ms.date: 2026-12-03
---

Tier: FULL (src change in `src/core`; basis: isolation value screen, a security control). Local checks run: `test_reference_grounding` (43 tests OK), `ruff check` OK, `mypy` 3 pre-existing errors identical with and without the change. The complete gate is the coordinator's; `rpi-checks.py --all` not run.

Changes

* `src/core/src/zava_forward/core/projection.py`: `_is_provenance_label`, applied in `out_of_scope_values` and `withheld_case_values` (also re-indented the adjacent condition).
* `src/core/tests/test_reference_grounding.py`: one test, fails without the change.
* Added `docs/reference/research/2026-12-03-issue-2773-live-r2.md` and evidence folder; updated `docs/reference/README.md` and `log.md`.
* Azure: re-registered evaluator version 9 and deleted it; created 2 Foundry evaluations (kept as evidence). No other estate change; no deploy.

Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Find last 3 evaluations and the 70% run | Proven | First pass note |
| Explain why last 3 were worse | Proven (evaluation design; logs) | First pass note |
| Run 5 to 10 more evals | Proven: 7 earlier plus 2 here (16/29, 1/7) | `results_a.json`, `results_b.json` |
| Do not revert relaxations | Proven | Git diff |
| Do not break chat, telemetry, isolation | Proven for targeted tests only; broad gate is the coordinator's | Test run |
| Live 6-character withhold gone | Proven on revision 0000327 | Log query, results |
| Live 8-character `gap.source` withhold | Fixed locally; unproven live (no deploy) | New test |
| Live contacts purpose and 10-character invoice status withholds | Unproven; values not identified | Needs other cases' data |
| Reach 21/30 reference score | Unproven; different sample | Round A reasons |
