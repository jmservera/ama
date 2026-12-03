---
title: Issue 2741 live round 2 research
description: Research for the live re-proof of the My Cases briefing on revision 0000324
ms.date: 2026-12-03
---

Disposition: executed. Revision `ca-cutover-test-demo-api--0000324` (image `075d3267d`, created 2026-12-03 09:32 UTC) is built from a tree that contains commit `56b840bebf` (record-matched briefing citations, #2746), so the earlier "needs redeploy" gap is closed by the estate itself. Round 1 notes: `docs/reference/research/issue-2741-live-verify-2026-12-03.md` and `issue-2741-briefing-citations-2026-12-03.md`.

Open criteria: (1) items cite sources with openable references live after the change; (2) content matches case data (unproven: model wording varies); regression tests and telemetry were proven earlier.

Plan of evidence: Playwright desktop probe of `#/my-cases` briefing (AI mode and rules mode), check `citation_basis`, citation count, openable links, greeting absence, screenshots; App Insights briefing spans; cross-check statement claims against case data via the API for content accuracy. No Azure change.

Planning Readiness: Ready.

## Findings (live, revision 0000324, desktop, synthetic demo)

* Greeting: 3 statements, none a greeting; `dropped_uncited` 1.
* Record-matched citations are live: statement 2 has `citation_basis` `record_match` with 4 citations (stage, days, address for ZF-2026-0973).
* Defect: statements 1 and 3 have `citation_basis` `none` and `unresolved` holding one comma-joined string such as `ZF-2025-0122, ZF-2025-0257, ZF-2025-0505`. `briefing_items` compares each unresolved marker to a single case id, so a marker that lists several case ids stays "unresolved", marks the statement contradicted and withholds its citations. Statement 3 (372, 253 and 217 days) matches case data (live GET of ZF-2025-0122, 0257, 0505: 372, 253, 217 days in stage) yet shows no sources. Same pattern in the top-level `unresolved` list.
* Raw JSON: `/tmp` only, not committed (contains no secrets).

Planning Readiness: Ready. Fix: split multi-id markers in `briefing_items`.
