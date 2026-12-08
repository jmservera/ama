---
title: Changes, issue 2784 live (2026-12-08)
---

Tier: focused (scripts/demo non-gate tooling; no src change). Local commit only; nothing pushed.

## Changes

* scripts/demo/check_demo_baseline.py: `check_law_answer` adds `provider <outcome>, hold <code>` to the FAIL detail when the model was not called (closed-form `Hold reason: <code>` only).
* scripts/demo/test_check_demo_baseline.py: `test_spend_held_fallback_names_the_hold`.
* docs/reference/research/2026-12-08-issue-2784-live.md and folder: live evidence; README index and log updated.

## Validation

* `python3 -m unittest test_check_demo_baseline test_reset_demo_baseline` in scripts/demo: 64 tests OK. `ruff check scripts/demo` and `ruff format --isolated --line-length 100 --check` on both edited files: clean.
* Live: 3 post-fix asks show `provider spend-held, hold liability-unknown`.
* Hosted CI for the exact head: not observed (local commit only).

## Per-criterion table

| Criterion | Status | Basis |
| --- | --- | --- |
| Read-only per-area PASS/FAIL/BLOCKED/NOT RUN | Proven | live run 1 |
| All eight named areas reported | Proven | live run 1 |
| Exit 0 only if all required pass | Proven | exit 1 live; unit tests |
| make demo-check | Proven | live run 1 |
| Law store check | Proven | 16 sources, 1313 provisions |
| --with-model-call | Proven as path; answers not met | case page 3/3, home page 0/3 spend-held |
| Release expiry warning before 2026-12-14 11:30 CET | Unproven today | BLOCKED; private SQL; 2026-12-04 read only |
| Consent expiry after 14 Dec | Unproven today | private SQL; 2026-12-04 read only |
| AI summary permission unchecked (0029) | Unproven | resident test account is not the 0029 resident |
| Time-dependent values | Proven | live run 1 |
| All required pass on live demo | Not met | AI ledger hold liability-unknown; two SQL-only rows BLOCKED |
| Depends on 2781 | Met | demo-baseline.md exists |

Open item for owner: the live ledger hold `liability-unknown` (no ledger or allowance change made, per rule).
