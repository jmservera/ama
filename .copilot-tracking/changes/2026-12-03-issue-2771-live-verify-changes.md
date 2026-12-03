---
title: Changes, issue 2771 live verification
ms.date: 2026-12-03
---

Refs #2771. No `src` file changed; tier focused. Evidence and documentation only.

## Files

* Added `docs/reference/research/issue-2771-live-verify-2026-12-03.md` (note) and `docs/reference/research/2026-12-03-issue-2771-live-verification/` (scripts, redacted JSON, screenshots, App Insights output, eval summary).
* Updated `docs/reference/README.md` (index) and `docs/reference/log.md` (appended entry).

## Validation run

* Live: Playwright on revision `ca-cutover-test-demo-api--0000331`; App Insights query; staff grounding eval 2 of 6 (baseline 2 of 6).
* Throwaway resources: evaluator version 9 deleted. No other Azure change.
* Not run: `src/core` and `src/api` suites (no source change); `rpi-checks.py --all` (forbidden).

## Per-criterion table

| Criterion | Status |
| --- | --- |
| AC1 grounded draft | Proven live (deterministic template draft with three case-grounded parts); model-written draft unproven: release admission denied, no approved `message` release |
| AC2 Outlook compose deep link | Proven live to the `window.open` call (host, path, `subject` and `body`, encoded, `_blank`, `noopener,noreferrer`); compose page and `to` not exercised (no Outlook sign-in, no case email) |
| AC3 no auto-send | Proven live (no non-GET request after click) |
| AC4 no extra resident personal data | Proven locally earlier; not re-proven live |
| AC5 tests and accessibility | Proven locally earlier; not re-run; assistive-technology testing out of scope |
| AC6 existing behaviour | Proven live for chat (6 of 6 HTTP 200) and telemetry (0 failed spans, 0 exceptions); isolation not re-tested |
| AC7 live test with test sign-in | Proven |
| Staff grounding no worse than 2 of 6 | Proven for one sample: 2 of 6 |
