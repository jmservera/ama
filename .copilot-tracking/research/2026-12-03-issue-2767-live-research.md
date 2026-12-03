---
title: Issue 2767 research (Aadi Kapoor case documents, async AI analysis)
ms.date: 2026-12-03
---

Research disposition: executed. Planning Readiness: Ready.

## Acceptance criteria (issue body has no checklist; derived, all unticked)

* C1 Valid synthetic documents exist for every case assigned to Aadi Kapoor; some pass, at least 30% have deliberate gaps.
* C2 AI summary and gap analysis of an uploaded document run automatically after upload.
* C3 They run asynchronously (the upload response does not wait for the model).
* C4 The UI shows the result automatically when done (polling or SSE, accessible live region).
* C5 No regression of chat relaxations, telemetry, isolation, existing tests.

## Findings

* Live probe (read-only, signed in as the demo user, role Retrofit Programme Manager): `/api/cases` returns 50 cases, all owned by Aadi Kapoor. Of them 33 have EPC, Survey, Design and Consent on the checklist, 10 miss Design and Consent, 5 miss Consent, 2 hold only EPC. Every existing document has `generated: true`: a placeholder record with no stored file, so neither "Read with AI" nor gap-check can read it (`gap_check.run` skips generated documents; `get_document` returns a stub). Result: `docs/reference/research/issue-2767-live-2026-12-03/probe-aadi-cases-result.json`.
* Seed convention: `src/core/src/zava_forward/core/demo_handoff_due_seed.py` and `demo_hazard_clock_seed.py` (inspect, apply, revert; marker field; audit entry; counts only; tested with a FakeStore in `src/core/tests/test_demo_*_seed.py`). Live runs happen inside the private demo network (SQL public access Disabled).
* Upload path: `server.py` act `upload` calls `Store.add_document` (scan, blob put, provenance event) and returns the case. `read_document` writes `doc.summary`; `gap_check.run` is read-only and per case. Gap check only reads non-generated text documents with a permitted AI derivative (`synthetic_safe` in the constructed demo).
* UI: `app.js` `documentsPanel` has manual "Read with AI" and "Check Documents for Gaps" buttons and an `aria-live=polite` region for gap output.
* No background job infrastructure for documents exists; `server.py` uses plain threads for warm-up only.

## Design direction

* New core module `demo_document_seed.py` with the same CLI shape; deterministic gap pattern (40% of sorted cases).
* New core module `doc_analysis.py`: service with a small thread pool. `schedule()` marks `analysis.state=queued` on the document and returns at once; the worker runs `read_document` then `gap_check.run`, stores a bounded result (`analysis`: state, finished time, gap items with kind, status, probability) and the summary in the existing `summary` field.
* API: schedule after upload; `GET /api/cases/<id>/doc-analysis` for state and results.
* UI: poll every 3 s while any document is queued or running, render into an `aria-live=polite` status region, stop when done or when the panel leaves the page.

## Not provable for the demo (recorded in the changes record)

* Live deployment of the new code (needs an image build and redeploy of the demo API, outside this task's authority); the seed against the live SQL store needs the private network. Proofs are local with synthetic data and Playwright.
