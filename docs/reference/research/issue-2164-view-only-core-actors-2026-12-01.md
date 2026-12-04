---
title: "Issue 2164 view_only refusal on core write actors (2026-12-01)"
description: Entra view_only principals with an eligible role are now refused by three core actors that previously relied on the API server guard, with a per-criterion table.
ms.date: 2026-12-01
---

Scope: synthetic demo, desktop only. Source change in `src/core` with a regression test; no credentials were read, no Azure resource was created or changed. Refs #2164.

## Finding

`assistants.authorize`, `_authorize_challenge_staff` and `sensor_review_draft._gate` refuse a `view_only` Entra principal in core. Three other actors that take `identity.verified(user)` did not: `bulk_edits._fresh_actor`, `forms._actor` and `ResidentDecisionMixin.resident_recorder`. Only the API POST guard (`server.py`) stopped such a principal, so a second caller of the core would have accepted it.

## Change and evidence

* Each of the three actors now discards a verified principal whose `view_only` flag is set, so the existing permission error fires.
* Test `test_view_only_entra_principal_with_eligible_role_is_refused` in `src/core/tests/test_bulk_edits.py` (JSON and SQL variants): an Entra principal with an eligible role passes `_fresh_actor`; the same principal with `view_only` is refused by all three actors. Without the source change both variants fail.
* `tests.test_bulk_edits` 41 OK; form suites (`test_form_review`, `test_form_criteria_5_6`, `test_form_staging`, `test_form_export`, `test_form_dependencies`, `test_form_review_pack`) OK. `ruff check` passes; `mypy` in `src/core` shows the same 3 errors as before the change.
* Tier FULL (source change) in intent; the complete gate is run by the coordinator, not here.

## Per-criterion table

| Criterion | Status | Basis |
| --- | --- | --- |
| Decide whether bound Entra staff inherit roster scope | Proven | 6a03928ccb on main; assistants tests |
| Test `view_only` with an eligible role | Proven, extended | New core-actor test above plus earlier assistants and sensor tests |
| Test scope bypass | Proven | Assistants and sensor draft tests (2026-11-23, 2026-11-27 notes) |
| Live behaviour with a restricted roster row | Unproven | Needs a live roster edit, excluded for the demo |
