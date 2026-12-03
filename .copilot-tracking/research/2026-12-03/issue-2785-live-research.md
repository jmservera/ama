# Research: issue 2785 portfolio wow figure (2026-12-03)

Research disposition: executed. Planning Readiness: Ready.

## Findings

* The build has no per-home grant amount. Cases carry `grants[].pending.amount` (null on the generated fixture) and `finance.budget.amount` on 14 of 980 generated cases only. `/api/stats` and the Overview tiles show counts, not money, so the figure needs a new read.
* "Waiting on consent or design evidence" is already defined in the build: `Store.EVIDENCE = (EPC, Survey, Design, Consent)` and `Store.checklist` using `is_available_case_document`. ZF-2025-0031 lacks Design and Consent (runbook row, generator output).
* Generator seed 20260901, as-of 2026-10-13 gives 443 open cases, of which 148 miss Design or Consent (78 both, 70 Consent only); funding status is Not started (142) or To prepare (6).
* docs/capstone/demo/demo-baseline.md is absent (issue 2781 open). Assumption: the baseline spec will read N and X from the same definition; this change makes the definition code, not prose.

## Definition chosen

Blocked home: open case, funding status not Confirmed, and Design or Consent not available. Indicative grant per home: sum over its measures of a fixed synthetic schedule (GBP, in code). X is the sum, N the count. Deterministic, no clock, no randomness, labelled synthetic.

## Smallest build

`insights.grant_blocked(cases)` added to `/api/stats` as `grant_blocked`, plus one static Overview tile. No new endpoint, no write path.
