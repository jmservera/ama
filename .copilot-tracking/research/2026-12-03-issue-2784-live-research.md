---
title: Issue 2784 research
ms.date: 2026-12-03
---

Research disposition: executed. Planning Readiness: Ready.

## Scope

Issue 2784 asks for `scripts/demo/check_demo_baseline.py` and `make demo-check`: a read-only PASS/FAIL/BLOCKED/NOT RUN report per area (deployment, Aadi, ZF-2025-0031, ZF-2025-0029, sensors, AI, wow figure, displayed time-dependent values), exit 0 only if all required areas pass. The issue has no tick-box criteria; the acceptance criteria are the sentences of its body (recorded as AC1 to AC8 in the changes record).

## Findings

* `docs/capstone/demo/demo-baseline.md` (issue 2781, open) is absent. Assumptions are therefore written into the checker (expected values from the issue text) and listed in the research note `docs/reference/research/issue-2784-live-2026-12-03.md`.
* `scripts/` and a `Makefile` do not exist; both are new.
* `tools/demo_preflight.py` already holds read-only az checks and revision/health/deployment logic; reuse its functions instead of duplicating.
* Live SQL is not reachable from this host (`Deny Public Network Access`; preflight reports counts UNAVAILABLE). Network is out of scope for change, so data checks go through the signed-in staff API (Playwright sign-in, GET only).
* Live API read paths found: `/api/me`, `/api/cases/<id>`, `/api/cases/<id>/sensors`, `/api/map?sensors=1`, `/api/handoffs/unaccepted`, `/api/law/sources`, `/api/law/sources/<id>`, `/api/assistants`, `/api/stats`.
* Live drift seen on 2026-12-03 (to be reported by the checker, not fixed): ZF-2025-0031 checklist shows Design and Consent present (rehearsal uploads), the map lists 100 homes with a sensor state (not a 20-home 10/10 cohort), and ZF-2025-0029 shows readings (sharing on).
* The release expiry is not exposed by any GET (`/api/assistants/releases` is POST only), so the expiry check is BLOCKED with an upper bound derived from the release version date plus `MAX_DAYS` (14).
* Law store: 16 sources, 1313 provisions confirmed live by summing `/api/law/sources/<id>` provisions.
* Resident AI-summary permission is only visible in the resident app; the checker reports it BLOCKED unless resident sign-in is supplied.

## Risks

* No GET-only proof of ledger, telemetry or assistant_events checkpoint state; reported NOT RUN.
* Wow figure definition is absent; assumption recorded (N overdue unconfirmed handoffs, X owned by Aadi, ZF-2025-0031 must be included).
