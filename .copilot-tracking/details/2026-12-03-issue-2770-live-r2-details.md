---
title: Issue 2770 live r2 details
ms.date: 2026-12-03
---

* Phase 1: probes are read-only GETs plus page views; credentials read at run time, never printed. Outputs hold no secrets.
* Phase 2: core `tests.test_rule_engine` and `tests.test_rule_engine_schema_current`, then api `tests.test_rule_alerts`.
* Phase 3: no src change; no push or PR.
