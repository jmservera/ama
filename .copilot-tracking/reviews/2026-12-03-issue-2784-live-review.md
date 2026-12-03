---
title: Issue 2784 review
ms.date: 2026-12-03
---

Review executed once, after implementation. Boundary: the commit's files listed in the changes record. Outcome: conformant with the qualifications below.

## Checked

* Read-only: all data reads go through the GET-only wrapper; the only browser write is the staff sign-in form. The sign-in secret is read at runtime and is absent from the output and evidence file (grep clean).
* Tests (10), ruff, ruff format and mypy pass; the live run produced the expected report and exit 1.
* The per-criterion table matches the evidence.

## Findings routed to later work

* The `make demo-check` target was not executed (`make` absent on host). Follow-up: run it where `make` exists.
* Baseline assumptions need confirmation when #2781 lands.
* Deployment FAILs (job-live-simulator image reference, API build commit `unknown`) are deployment findings, not checker defects.
* Release expiry, consent expiry and resident AI-summary permission stay BLOCKED until a read path exists.
