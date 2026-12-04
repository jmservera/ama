---
title: Issue 2767 phase details
ms.date: 2026-12-03
---

## P1 seed

* Select cases whose `owner` equals the owner name argument (default `Aadi Kapoor`), sorted by id.
* Gap rule: index modulo 5 equal to 1 or 3 gives a gap case (40%, above the 30% floor). Gap kind A (index mod 5 = 1): no Consent file. Gap kind B (mod 5 = 3): Design file is a blank specification template and Consent file is an unsigned form.
* Valid case: EPC, Survey, Design, Consent text files holding the required wording. All `text/plain`, `ai_derivative=synthetic_safe`, marker `demo_document_seed`, scan via `store.scan_new_document`.
* Idempotent: a case already holding seeded documents is skipped. `revert` removes marked records and blobs.
* Content uses only the case id, the synthetic address and fixed text; no resident names.

## P2 service

* `DocAnalysis(store, workers=2)`. `schedule(user, case_id, doc_id)` writes `analysis={state: queued}`, saves, submits job. Job: running, `read_document`, `gap_check.run`, then done or failed (generic message, no exception text). A document left queued or running with no active job is reported `interrupted`. `ZF_AUTO_DOC_ANALYSIS=0` disables scheduling.

## P3 API and P4 UI

* `upload` branch schedules after `add_document`. `GET /api/cases/<id>/doc-analysis` returns documents with state, summary (projected) and gap items, staff roles only.
* `documentsPanel`: status region `role=status aria-live=polite`; poll 3 s; plain-language text; stop on done or disconnect.
