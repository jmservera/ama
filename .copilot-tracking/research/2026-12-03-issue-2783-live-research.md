# Research: issue 2783 demo baseline reset (2026-12-03)

Disposition: executed. Planning Readiness: Ready.
Task: build `scripts/demo/reset_demo_baseline.py` and `make demo-reset` (issue 2783, refs 2781 spec, 2785 wow tile).

## Scope and assumptions

* `docs/capstone/demo/demo-baseline.md` (issue 2781) is absent in this worktree; 2781 is open. Baseline values are taken from the issue 2783 and 2781 text. Assumption: the 2781 spec will carry the same values; the script keeps them in one `BASELINE` table so the spec author can align it.
* No `Makefile` and no `scripts/` directory exist; both are created.
* Headless API login is impossible: the Easy Auth app (client `0dbb6baf...`) is a confidential client; ROPC returned `invalid_client`, and the Azure CLI/VS public clients returned `AADSTS65001`. A Playwright sign-in is the only route, so `scripts/demo/demo_session.py` saves the session cookie (mode 0600) and the reset script reads only that cookie file.
* Deployed staff API exposes no route that deletes a document, resets a stage/owner, or edits sensor consent. Document removal exists only as the store-level `demo_document_seed revert` (all seeded cases) and retention approval (date-gated). Sensor consent writes exist only through `SensorConsumer.configure` (SQL principal; `tools/demo_consent_mix.py`) and the resident app `/demo/sensor-consent` under a resident session.

## API surface used (employee app, session cookie)

* `GET /api/me`, `GET /api/cases/{id}`, `GET /api/cases/{id}/sensors`, `GET /api/assistants/proposals?case_id=&after=` (cursor), `POST /api/assistants/proposals/{id}/review` with `{action:"reject", revision, note}` (needs the Programme Manager role; optimistic `revision`, 409 on race; `reject` is allowed on any state).
* Read model refresh: `GET /api/progress` (existing); the 2785 wow endpoint does not exist yet, so the step is configurable and reports `absent` on 404.
* Rollout guard: read-only `az containerapp revision list` (only list/show verbs).

## Live read-only survey (2026-12-03 ~11:35 UTC, signed in as Aadi Kapoor, no writes)

| Fact | Observed | Baseline | Resettable by API |
| --- | --- | --- | --- |
| ZF-2025-0031 checklist | EPC, Survey, Design, Consent all present (Design, Consent files from `Demo document seed`, 2026-12-03, issue 2767) | EPC, Survey present; Design, Consent missing | No (needs `demo_document_seed revert`, SQL principal, affects every seeded Aadi case) |
| ZF-2025-0031 owner | owner Aadi Kapoor; status text "Waiting on Helen Marsden"; waiting_on Helen Marsden | owner, status and next action Aadi Kapoor | No route found; reported as drift |
| ZF-2025-0031 handoff | Offered to Miguel Garcia, not accepted, due 2026-10-16 (overdue), no confirmed receiver | same | Matches |
| ZF-2025-0031 proposals | 29 records, 3 `ready` unreviewed (quality-evidence), the rest failed/disabled | 0 AI suggestions | Yes: reject `ready` with note "demo reset" |
| ZF-2025-0031 sensors | `consent-withheld` (unknown) | withheld on the map (runbook) | Matches |
| ZF-2025-0029 proposals | 28 records, 3 `ready` | none ready | Yes |
| ZF-2025-0029 sensors | state `ok`, fresh (consent granted) | resident sensor choice unchecked | Not via employee API (resident session or SQL) |
| ZF-2025-0030 | proposals 50+ (paged), 8 `ready`; sensors ok, fresh; Consent doc missing | sensors fresh | Matches for sensors |
| ZF-2025-0355 | sensors ok, fresh | fresh | Matches |

Proposals are an append-only ledger; "0 AI suggestions" is read as zero `ready` unreviewed proposals. Terminal records (failed, disabled, stale) are history and untouched (ledger rule).

## Design decisions

* Pure planner (`plan(snapshot, baseline, demo_date)`) separate from an `Api` protocol so unit tests use a fake; no live mocking in the script.
* Dry-run default; `--apply --target demo` needed to write; refuse unless `ZF_DEPLOYMENT_PROFILE=demo` and resource group is `ama`; abort if any planned write target is outside the allowlist; refuse if a rollout is in progress (more than one active revision or traffic not 100 or health not Healthy).
* Snapshot `before.json` before writes, `after.json` after, `report.md` with case ids only (no resident names, no tokens, no document names).
* Idempotent: second run plans zero writes. Items that no API can repair are reported `manual` with the exact command, and make the exit code 3 (apply) or 1 (`--check`).
* Option (b) time values: `--demo-date` (default 2026-12-14); handoff must be overdue at the demo date and consent expiry must fall after it (target 2026-12-21).
* `--prune-retry-events` is optional and limited to reporting `failed`/`disabled` ledger rows count; deletion would break the ledger rule, so it only plans a compensating note and is disabled by default (reports not-supported).

## Per-criterion proof plan

Criteria are the issue 2783 body items; each is proven by unit test, a read-only live dry run, or stated unprovable (apply is run later by the coordinator).
