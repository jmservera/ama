# Critique: issue 2783 plan (single pass, 2026-12-03)

Execution: one pass by the worker against the final candidate plan; no independent reviewer was spawned. Verdict: proceed with direct amendments.

| # | Finding | Severity | Disposition |
| --- | --- | --- | --- |
| 1 | Plan assumed the reset could repair documents, owner and sensor consent via API. Research shows no such routes. | High | Applied: those items become `manual` findings with exact commands; the script never claims them reset. |
| 2 | "Reject rehearsal artifacts" could sweep the whole proposal ledger (terminal failed/disabled rows). | High | Applied: only `ready`, unreviewed, `actionable` proposals on allowlist cases; paging via `after` cursor; revision race (409) is retried once from a fresh read. |
| 3 | Allowlist abort must be enforced at the write seam, not only in the planner. | High | Applied: `GuardedApi` wrapper refuses any write whose case id is not allowlisted. |
| 4 | Secrets: cookie must never reach logs, snapshots or report. | High | Applied: cookie read from a 0600 file, only used in the header; report and snapshots carry case ids, states and counts only; test asserts the cookie string is absent. |
| 5 | Idempotency and dry-run default must be test-provable with a fake that records writes. | Medium | Applied: fake API tests for dry-run (no writes), apply (writes), second apply (no writes). |
| 6 | `--prune-retry-events` cannot delete (ledger history rule). | Medium | Applied: option is accepted but reports `not-supported: ledger history is never deleted`. |
| 7 | Baseline spec 2781 is absent; values may later differ. | Medium | Applied: single `BASELINE` table, assumptions recorded in research. |
| 8 | Tier: new tool under `scripts/` and `Makefile`, no `src/` change. | Info | Focused tier; `src/` untouched, so no FULL gate; no `rpi-checks.py --all`. |
