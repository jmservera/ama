---
title: Issue 2600 round 3 changes (2026-12-01)
ms.date: 2026-12-01
---

Tier: FULL (src change in `src/core`, AI priority path). Basis: changes the model input of one task; no permission, deployment, secret, dependency or gate change. No Azure mutation. `rpi-checks.py --all` not run (coordinator runs gates). Hosted CI for the exact head is not observed (local commit, no push).

## Changes

* `src/core/src/zava_forward/core/ai_tasks.py`: `priority_cite_instruction(sources)`.
* `src/core/src/zava_forward/core/store.py`: `Store.ai_priority` appends it to the user prompt. `PROMPTS`, `CITATION_RULE`, validators and withheld-value checks unchanged, so `prompt_version` and release records stay valid.
* `src/core/tests/test_priority_validation_failure.py`: prompt lists citable labels and a reply copying them validates.
* New note `docs/reference/research/issue-2600-live-round3-2026-12-01.md`, index and log entries.
* Evidence scripts: `.copilot-tracking/evidence/2026-12-01/issue-2600-live-r3/`.

## Validation

* Core: 882 targeted tests OK, 230 skipped (SQL) (priority, AI, resident decision, data protection, bounded invariants, consumption, coordinator, cutover audit, owner override families). `ruff check` clean on changed files. `mypy` in `src/core`: 3 pre-existing errors (two missing OpenTelemetry stubs, one unused ignore in `synthetic/device_provision.py`), none in changed files.
* Api: 293 targeted AI and priority tests OK, 12 skipped. `mypy` in `src/api`: clean.
* Not run: full `src/core` and `src/api` discover, hosted CI, the complete local gate, and live re-verification (needs a deploy of this commit).

## Per-criterion table

| Criterion | Status | Evidence or reason |
|---|---|---|
| Four tasks dispatch to the model live | Dispatch proven; model text shown for 2 of 4 | funding_draft and read_document publish model text (earlier notes). Priority dispatches (355 to 390 completion tokens, three calls on revision `0000290`) but live `validation_failure` is `no_cited_items`; fix is local and undeployed. Briefing is withheld for the Programme Manager session. Coordinator-role briefing unproven: no credential |
| Role decision recorded | Proven | Programme Manager not added to `briefing` or `read_document`; earlier notes and runbook row |
| Read with AI reaches the model | Proven | 237 tokens, `source: ai`, validated, `synthetic_safe` fixture (post-deploy note) |
| Spans visible in appi-cutover-test | Proven (round 2 counts) | `AppDependencies` 1601, `AppRequests` 552 in 30 minutes; not re-queried this round |

Unproven: priority success after the fix (needs deployment); Coordinator, Grants and Quality sessions (no credential); hosted CI; the cause of the 19:47 to 20:03 API stall.
