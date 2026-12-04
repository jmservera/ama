---
title: Issue 2767 review, pass 2
ms.date: 2026-12-03
---

Review executed once on the final diff. Outcome: conformant for the local scope; C3 (live timing) and C6 (live fix) unproven.

## Checks

* The fix narrows `interrupted` to old or undated pending records; fresh work from another replica stays pending. A missing or unparsable `queued_at` counts as stale, so no record can show "checking" forever.
* Unit tests cover both branches; related suites, ruff and mypy pass.
* No secrets or document text in artifacts; live outputs are counts and screenshots. The seed is revertible (`revert`).
* Live proof files uploaded to two demo cases are synthetic and labelled.

## Routed follow-ups

* Redeploy with the fix and re-run `live_async_proof.py` to close C6 and C3.
* Investigate the 6 to 26 s upload latency on the live app.
* Model 429s limit the live gap demonstration; consider a higher quota.
