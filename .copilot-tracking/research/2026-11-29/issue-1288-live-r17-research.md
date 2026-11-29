---
title: Issue 1288 live r17 research
ms.date: 2026-11-29
---

Research disposition: executed. Planning Readiness: Ready.

## Evidence

* Prior audit: `docs/reference/research/issue-1288-live-r16-quality-sensor-evidence-2026-11-29.md`. Criteria 3 to 8 were left open there; the shared allowance reset window (about 14:48Z) has passed.
* Live demo API `ca-cutover-test-demo-api` revision `0000206` held none of the walkthrough opt-ins. Revision `0000207` (16:12Z) added a fresh authority label, 30 calls, 300000 tokens, 2 hours, proactive on, scan interval 30 s, scan size 100, and the two synthetic-demo opt-ins. Record: `.copilot-tracking/evidence/2026-11-29/issue-1288-live-r17/azure_set.txt`.
* The live SQL database showed write-lock contention (`cause=sql-write-lock-busy`, HTTP 503 on assistant reads) while other demo workers used it; reads succeed on retry.
* Source reading: a model output is replaced by the role-withheld text when any of three rules fires (`FORBIDDEN` phrase, withheld case or scope value, regulatory output guard) in `_output_violates_visibility`, and the review flag then drops to non-autonomous. The API does not say which rule fired, so r16's withheld finding could not be diagnosed.

## Planning readiness

Ready. Re-run the live walkthrough bounded by the allowance; add a rule-name-only diagnostic (`role_withheld_reason`) with a unit test; record criteria per evidence.
