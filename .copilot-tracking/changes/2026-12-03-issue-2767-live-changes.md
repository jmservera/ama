---
title: Issue 2767 changes record
ms.date: 2026-12-03
---

Status: implemented and reviewed once. Refs #2767. Local commit only; nothing pushed.

## Files

* Added `src/core/src/zava_forward/core/demo_document_seed.py` and `tests/test_demo_document_seed.py` (6 tests).
* Added `src/core/src/zava_forward/core/doc_analysis.py` and `src/api/tests/test_doc_analysis.py` (8 tests).
* Changed `src/api/src/zava_forward/api/server.py` (upload scheduling, `GET /api/cases/<id>/doc-analysis`), `web/app.js` (polling live region), `src/api/pyproject.toml` (mypy override for the new test module).
* Docs: `src/core/README.md`, `docs/reference/README.md`, `docs/reference/log.md`, research note `docs/reference/research/issue-2767-live-2026-12-03.md` with probe and proof scripts, results and screenshots.

## Validation

* Targeted api tests: 274 passed (accessibility baseline, content standard, gap check, document controls, role endpoint inventory, ai tasks, case journey, ui support) plus `test_doc_analysis`.
* Core `test_demo_document_seed`: pass. ruff check clean; mypy clean in `src/api`; three mypy errors in `src/core` are in untouched files (`telemetry.py` OTel imports, `device_provision.py:127`).
* Local Playwright proof: 9 of 9 checks passed.
* Tier: FULL because `src/` changed. `rpi-checks.py --all` was not run; the coordinator owns the full gate. No `src/api/checks/` script changed, so the scenario manifest SHA is untouched.

## Per-criterion table

| Id | Criterion | Status | Evidence or reason |
| --- | --- | --- | --- |
| C1a | Valid synthetic documents for every Aadi Kapoor case | Proven locally | core seed tests, local proof 10 of 10 |
| C1b | At least 30% with deliberate gaps | Proven locally | 40% |
| C1c | Seed applied on the live demo | Unproven | Private-network database; a live data write is outside this task's authority |
| C2 | Automatic summary and gap analysis after upload | Proven locally | api tests, local proof |
| C3 | Asynchronous | Proven locally | upload 0.30 s against a 2 s model call |
| C4 | UI updates itself in an accessible live region | Proven locally | browser check, `role=status`, `aria-live=polite` |
| C5 | No regression | Proven locally | targeted suites above |
| C6 | Behaviour on a redeployed live app | Unproven | Redeploy is a production change; not authorised |

## Divergences

* The issue has no checklist, so criteria were derived from its body.
* Live seeding and deployment were not performed; proof is local with synthetic data and a keyword stand-in model.
