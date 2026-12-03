---
title: Issue 2768 changes record
ms.date: 2026-12-03
---

Tier FULL (src change in `src/core`): classification basis is the source edit. `rpi-checks.py --all` was not run; the coordinator runs gates. Nothing was pushed, deployed or written to live data.

## Changes

* `src/core/src/zava_forward/core/assistants.py`: `_listing` orders by state rank (ready 0, pending and leased 1, other 2, stale 3, failed 4, disabled 5) then id, with a keyset cursor that reads the rank from the cursor row; an unknown cursor row raises `Invalid proposal cursor.`
* `src/api/tests/test_assistants.py`: `test_listing_leads_with_actionable_proposals_and_pages_by_rank` (fails without the change, passes with it).
* `docs/reference/research/issue-2768-live-2026-12-03.md` (evidence), `docs/reference/README.md`, `docs/reference/log.md`.

## Divergence

The implement-start witness recorded a qualification that source was already dirty: the edit was first made before the plan artifacts existed, parked, then reapplied after the changes record. No content changed.

## Validation

* `src/api` `tests.test_assistants`: 188 tests OK (74 skipped, SQL Server cases). Related suites (assistant_release, real_ai_acceptance, document_controls, error_logging, case_journey, list_export_inventory, role_endpoint_inventory): 226 tests OK (16 skipped).
* `src/api` mypy clean; `src/core` mypy shows 3 pre-existing errors (missing OTLP exporter stubs, one unused ignore) in files not touched. ruff check passes. `ruff format --check` on `assistants.py` reports reformatting needed; the file was not formatted before this change and CI formats only `infra/` Python.
* Hosted CI was not observed (no push).

## Per-criterion table

| Criterion | Proven or unproven | Evidence and reason |
| --- | --- | --- |
| C1 Find the cause | Proven (dominant cause) | `financial-held` on 264 rows, seeded away by #2737; listing order buries ready rows |
| C2 Fix the cause | Proven: spend hold live; queue order unit-proven only | No new `financial-held` for two hours; order fix not deployed |
| C3 Demo data so the queue demos well | Unproven (partly) | Ledger history cannot be deleted; new ready rows on 0029 or 0031 would break the baseline; no deployed order proof |
| C4 Remaining malformed model replies | Unproven | 18 spans in 12 hours; rejecting rule not logged |
| C5 Existing behaviour kept | Proven by tests | Suites above; no chat, telemetry or isolation code touched |
| C6 Live test with test user, no credentials printed | Partly proven | Read-only live API and App Insights proof; ordered queue and screenshot unproven until deploy |
