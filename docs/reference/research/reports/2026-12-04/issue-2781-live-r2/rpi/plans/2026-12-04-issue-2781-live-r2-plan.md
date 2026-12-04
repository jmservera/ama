---
title: Issue 2781 plan, second live pass 2026-12-04
---

Refs #2781. Tier: FULL for the `src/core` change (never `rpi-checks.py --all`; local commit only).

## Evidence gathered (Research executed)

* Live check 10:30 UTC: 32 PASS, 0 FAIL, 6 BLOCKED (stray-file row now PASS; law source row timed out once).
* Live gap check on ZF-2025-0031: 5 browser/API runs. Outcomes vary with Decision API 429s. Real defect: when the second readable file gets a 429 the result is `proposed`, reason `rate-limited`, and Survey and Consent read "likely missing" from the EPC file alone while `condition-survey.txt` was never read. A claim of missing without reading every readable file contradicts the abstain principle.
* Abstain path (C2b) proven live: two runs returned `abstained`, `rate-limited`, all items `not checked`, manual route.

## Phases

1. Fix `src/core/.../gap_check.py`: when any readable document went unanswered (model failure, rate limit, spent bound, refusal), set `incomplete` true and downgrade `likely missing` to `uncertain`; chat text states the partial read. Add focused tests in `src/api/tests/test_gap_check.py`.
2. Run targeted tests, mypy, ruff for `src/core`; api test_gap_check.
3. Update spec `demo-baseline.md` gap-check section, research note r2, changes record with per-criterion table.
4. Review once.

## Critique (single, final candidate)

* Downgrade-only change keeps all current outputs for complete reads, so existing tests stay valid. Compatible.
* Web UI change rejected for this task: it would trigger WCAG/content gates; `reason` is already in the payload and the downgraded status is safe. Routed to follow-up.
* Not applying any live data change: removing documents is hard to reverse and the strays are no longer model-readable.
Verdict: proceed.
