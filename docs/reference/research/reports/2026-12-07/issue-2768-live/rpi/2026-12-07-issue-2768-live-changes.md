# Changes: issue 2768 (2026-12-07)

Status: complete. Tier FULL (src change); no complete gate run, no push, no deploy.

* src/core/src/zava_forward/core/assistants.py: oversize guard in `_due`, `_oversize` helper, actionable-first listing order.
* src/api/tests/test_assistants.py: two new tests.
* docs/reference/research/2026-12-07-issue-2768-live-r26.md, media screenshot, README index, log.
* Tests: api test_assistants 193 OK (76 skipped); core test_assistants_identity 6 OK; ruff and api mypy clean; core mypy 3 pre-existing errors.

## Per-criterion proof status

| Criterion | Status | Evidence |
| --- | --- | --- |
| C1 Find the cause | Proven for spend-hold stored as failed, release denial (OQ-017) and oversize rescans (511 rows). Unproven: why `returned` and `timeout` replies fail, the 12-06 bursts and whether the banner is exhaustion or expiry (no log or pool-row access for the test user) | F2 to F5 |
| C2 Fix the cause | Unit-proven only (oversize guard, actionable-first order); not deployed, so no live effect. The hold fix is live (F3) | Validation |
| C3 Demo data so the queue demos well | Partly proven: ready rows lead. Unproven: an actionable top card, because releases need a named human (OQ-017), history is append-only and the baseline forbids allowance changes | F1, F5, F6 |
| C4 Malformed model replies resolved | Unproven: 201 `returned` rows; reasons logged by r10's fix are not read | F2 |
| C5 Existing behaviour kept | Proven by the suites above; no chat, telemetry, isolation or envelope change | Validation |
| C6 Live test with the test user | Proven: signed-in read path and desktop screenshot on revision 0000370 | F1, F6 |

