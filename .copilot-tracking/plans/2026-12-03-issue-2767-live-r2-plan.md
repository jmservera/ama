---
title: Issue 2767 plan, pass 2
ms.date: 2026-12-03
---

* [ ] Phase 1: `doc_analysis.view` reports `interrupted` only for pending records older than 900 s or without `queued_at`.
* [ ] Phase 2: update `test_doc_analysis.py` (fresh pending from another replica stays pending; stale becomes interrupted).
* [ ] Phase 3: validate (targeted api tests, ruff, mypy), rebuild nothing live, record the live proof and the per-criterion table.
* Tier: FULL (src changed); `rpi-checks.py --all` is not run here.
