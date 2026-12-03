---
title: Issue 2767 changes record, pass 2
ms.date: 2026-12-03
---

Status: implemented. Refs #2767. Local commit only; nothing pushed.

## Live actions already taken (owner-authorised demo)

* Ran `demo_document_seed apply` on `ca-cutover-test-demo-api` through `az containerapp exec`: 2546 synthetic files, 670 cases, 268 gap cases. Revertible with `revert`.
* Uploaded three small synthetic proof files (names starting `live-proof` or `live-async-proof`) to cases ZF-2025-0148 and ZF-2025-0331. They are labelled synthetic in the source field.

## Files

* `src/core/src/zava_forward/core/doc_analysis.py`: `view` reports `interrupted` only for pending records older than 900 s or without a usable `queued_at` (defect: a poll that reached the other replica showed `interrupted` while the job ran).
* `src/api/tests/test_doc_analysis.py`: the abandoned-job test became two tests.
* Docs: `docs/reference/research/issue-2767-live-2026-12-03-r2.md` with scripts, results and screenshots in `issue-2767-live-2026-12-03-r2/`; index and log updated.

## Validation

* `test_doc_analysis`, `test_gap_check`, `test_accessibility_baseline`, `test_content_standard`: 74 passed. ruff check and format clean on the changed files; mypy clean in `src/api`.
* Tier: FULL because `src/` changed. `rpi-checks.py --all` not run (coordinator owns the gate). No `src/api/checks/` or web file changed.
* Live: the fix is not deployed (no push; redeploy outside this task).

## Per-criterion table

| Id | Criterion | Status | Evidence or reason |
| --- | --- | --- | --- |
| C1a | Valid synthetic documents for every Aadi Kapoor case | Proven live | 2546 files across 670 cases; second inspect 0 to seed |
| C1b | At least 30% with deliberate gaps | Proven live | 268 of 670 (40%); gaps shown by the live gap check |
| C1c | Seed applied on the live demo | Proven live | `apply` output and idempotent `inspect` |
| C2 | Automatic summary and gap analysis after upload | Partly proven live | Summary appears without a click; gap result abstains when the model returns 429 |
| C3 | Asynchronous | Proven locally only | Local 0.30 s vs 2 s model call; live steps could not be separated (upload took 6 to 26 s) |
| C4 | UI updates itself in an accessible live region | Proven live and locally | Browser check; person-run assistive-technology testing not required |
| C5 | No regression | Proven locally | 74 targeted tests, ruff, mypy |
| C6 | Correct behaviour on the live app across replicas | Unproven | Defect reproduced live; fix proven in unit tests only; not redeployed |

## Divergences

* The issue has no checklist; criteria are derived from its body.
* Live changes: seed applied; three synthetic proof files uploaded to ZF-2025-0148 and ZF-2025-0331; no resource created.
