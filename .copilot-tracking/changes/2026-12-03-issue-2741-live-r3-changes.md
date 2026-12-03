---
title: Issue 2741 live round 3 changes
description: Changes record with per-criterion proven and unproven table
ms.date: 2026-12-03
---

## Changes

* Added [research note](../../docs/reference/research/issue-2741-live-r3-2026-12-03.md), its evidence folder (two screenshots, redacted probe output), an index entry and a log entry.
* No source change; no divergences. Tier: focused (documentation only); no full-tier receipt needed and `rpi-checks.py --all` was not run.
* Validation: `test_ai_tasks` and `test_briefing_hax_states` in `src/api`, 107 tests OK. Web guidance: no web file changed. No Azure resource created, no production change.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| No greeting as an item | Proven live | 3 calls on revision 0000328, none a greeting |
| Each item cites sources with openable references | Proven live for record-matched sources; unproven for model-emitted citations | "Sources used" and case links on all 3 rendered items; the model emits no accepted citation markers (not fixable in the frozen prompt scope) |
| Content matches case data | Partly proven | 372 days and Moorfield claims match live case data; no repeatable accuracy measure; banner stays "Unverified" |
| Regression tests | Proven | 107 targeted tests OK |
| Telemetry keeps working | Proven live | 17 briefing spans, 0 failed, 0 exceptions in 40 minutes |
