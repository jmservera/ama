---
title: Issue 2736 alert 503 critique
ms.date: 2026-12-03
---

Critique executed once on the final candidate plan. Verdict: proceed with direct amendments.

## Candidate

`RuleEngine.__init__` skips the write transaction on SQL Server when a read-only check shows the four tables and their append-only guards (ledger kind or triggers) already exist.

## Findings and dispositions

* Could hide real unavailability. Disposition (applied): the check only avoids a write; a failed read, a missing table or a wrong ledger kind propagates or takes the locked path, and `_rule_alerts` keeps its 503 and wording unchanged. Test asserts the read error propagates.
* Wrong ledger kind must still be reported. Disposition (applied): such a schema is "not current", so the locked path raises its `ValueError` as before.
* Tampered guard (trigger dropped). Disposition (applied): non-ledger databases need the `_append_only` triggers for the check to pass; otherwise the locked path recreates them.
* The other two requests in each triplet are not fixed. Disposition: accepted limit, recorded as follow-up; the issue text concerns the alert coverage message.
* Live proof needs a deploy. Disposition: recorded unproven; the worker does not deploy.
* Skipping the SQLite path. Disposition (applied): SQLite has no application lock, so its behaviour is untouched.
