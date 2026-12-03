---
title: Issue 2767 plan
ms.date: 2026-12-03
---

Tier: FULL (src change). `rpi-checks.py --all` is not run by this worker; the coordinator runs gates.

* [ ] P1 Core seed `demo_document_seed.py` plus tests (src/core/tests/test_demo_document_seed.py).
* [ ] P2 Core `doc_analysis.py` service plus tests.
* [ ] P3 API wiring: schedule after upload, GET doc-analysis route, API test.
* [ ] P4 UI: polling live region in `documentsPanel`; accessibility and content-standard tests.
* [ ] P5 Local Playwright proof (synthetic store), research note with per-criterion table, README and log updates.
* [ ] P6 ruff, mypy, targeted tests, commit.

Details: `.copilot-tracking/details/2026-12-03-issue-2767-live-details.md`. Critique: `.copilot-tracking/plans/2026-12-03-issue-2767-live-critique.md`.
