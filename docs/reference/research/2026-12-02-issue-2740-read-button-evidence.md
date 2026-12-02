---
title: Read saved document button evidence (issue 2740, 2026-12-02)
description: Cause, fix and per-criterion proof for the Read saved document button missing on some regulatory reference sources, with the live-demo limit
ms.date: 2026-12-02
---

Refs #2740. Synthetic demo, desktop only, owner decisions of 2026-11-18. Live target: ca-cutover-test-demo-api (image 64b022a7f, the pre-fix build). Sign-in used the existing test user read at runtime; no credential was printed.

## Cause

* The lookup and alerts panels (`regulatorySources` in `chat.js`) listed provision citations with no Read saved document button at all, so MEES and other sources found there could not be opened.
* The server route `/api/law/documents/{id}` refused every source outside `DISPLAYABLE_SOURCES`, the union of the grounding topic allowlists in `reference_grounding.py`. Live, the MEES consultation and Awaab's phase 2 ids returned 403 while `mees-government-response-2026`, `awaabs-law-phase-1-guidance-2025` and `pas-2035-bsi-overview` returned 200. That is why some sources opened and others did not.
* The reader id pattern allowed exactly four ordinal digits; the store formats `{i:04d}`, which widens past 9999. Latent only.
* Ruled out: the 200 character limit. `_stored_evidence` truncates stored ids at 200 characters but real ids are under 70; `MAX_VALUE` limits case-record values only.
* `reference/status` has no saved document and stays without a button by design.

## Fix

* Lookup and alerts source lists now render the button.
* The document route no longer uses the allowlist. It stays role-gated, hash-verified (409 on mismatch) and returns 404 for unknown ids.
* The reader accepts four or more ordinal digits.

## Live reproduction (pre-fix image)

* Employee assistant, 9 questions across every skill and General help: every `reference/<provision id>` citation showed the button; only `reference/status`, workflow and case-record sources did not. A missing button on a chat citation was not reproduced.
* `GET /api/law/documents/<id>` returned 403 for the MEES consultation and some Awaab's phase 2 ids, 200 for the three sources named above.
* The lookup panel could not be driven headlessly in the live run (tab content stayed hidden), so its cause is from code. Screenshots were kept outside the repository.

## Local proof

* `src/api`: `tests.test_lawstore tests.test_grounding_reader tests.test_content_standard tests.test_accessibility_baseline tests.test_list_export_inventory`: 116 tests OK, 14 skipped (browser and MSSQL prerequisites).
* `src/core`: `tests.test_reference_grounding`: 26 tests OK.
* `src/api` mypy: no issues. `ruff check` clean on changed files; `ruff format --check` clean on changed Python files (`test_lawstore.py` was already unformatted at HEAD and is left as is).
* New tests: every grounded reference id from a locally seeded store opens through the reader id mapping; wide ordinals open; the lookup and alert panels call the button; the route returns 200 for the MEES consultation and Awaab's phase 2 guidance.

## Criteria

| Criterion | Status | Evidence |
| --- | --- | --- |
| C1 find the cause | Proven (code and live route) | Cause section; live 403 versus 200 |
| C2 every grounded regulatory reference with a saved document is openable | Proven locally; unproven live | Local seeded-store test and route test; demo not redeployed (deploy not authorised) |
| C3 telemetry keeps working | Proven by scope | No `invoke_agent`, model or token code changed; telemetry tests unchanged and passing |
| C4 regression tests | Proven | Four new or updated tests |
| C5 targeted tests and ruff | Proven | Local proof section |
| C6 commit locally | Proven | Local commit, not pushed |
| Owner transcript "sources 3,4" matched one to one | Unproven | Transcript unavailable; live chat citations all showed the button |
| Lookup panel button shown live | Unproven | Panel not drivable headlessly; image predates the fix |

## Residual risk

Removing the allowlist widens the decision recorded in the #2693 evidence (U3, source-owner display rights unconfirmed). The route remains role-gated and hash-verified and the reader shows the saved-copy notice. The source owner should confirm display rights for the newly openable sources.
