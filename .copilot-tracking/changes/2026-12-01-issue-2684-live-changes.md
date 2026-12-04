# Changes: issue 2684 (2026-12-01)

Tier: FULL (src code changed); the complete gate is run by the coordinator, not here. Focused local checks run: `src/core` `test_chat_panel` (76 tests OK, three new), core guard, case-answer and AI eval tests, `src/api` chat tests (161 OK, 1 skipped), ruff check and format on `chat_panel.py` and its test, full `src/core` suite (4529 tests: failures only in `test_device_registry_azure`, `test_telemetry` and `test_discovery_assistant_demo`, caused by missing `azure.iot.hub`, OpenTelemetry exporters and an uninstalled `zava_forward`; none touch chat). mypy in `src/core` reports 3 errors that are identical without this change (missing OpenTelemetry exporter stubs, one unused ignore in `synthetic/device_provision.py`).

## Source changes

* `src/core/src/zava_forward/core/chat_panel.py`: the thread's own case id is a known label, not an unsupported figure; new `unsupported_reason`; content-free `withhold_reason` in the turn receipt for each withhold branch.
* `src/core/tests/test_chat_panel.py`: three regression tests.
* `docs/reference/research/issue-2684-live-2026-12-01.md` (+ probe script, screenshot), `docs/reference/README.md`, `docs/reference/log.md`.

## Live change (authorised demo estate, resource group `ama`)

`ca-cutover-test-demo-api` revision `--0000287` to `--0000288`: removed the stray crash-looping container `ca-cutover-test-demo-api`, set `api` to image `57a1f985e`. No throwaway resource created; no secret printed. `sensor_consumer.py` untouched.

## Per-criterion table

| Criterion | Status | Basis |
| --- | --- | --- |
| Find the rejected status or figure, citation or guard, content-free reason code, guard not weakened | Partly proven | Cause by code path, local reproduction and live differential (4 of 4 withheld with id, 3 of 3 answered without). Reply text unreadable, so inferred. Reason code and tests pass locally; not deployed so no live code seen. |
| Funding-blocker question returns grounded answer or justified withhold with visible reason | Unproven live | Deployed build unchanged; needs image build and deploy. |
| `/healthz` and first chat reply within 5 s warm, or cause documented | `/healthz` proven; chat reply not met, cause documented | 0.05 to 0.5 s after revision `--0000288`; chat 4.6 to 12.5 s (model call); cold start from min replicas 0 documented. |

## Deviations

* The Azure revision fix happened during Research, before the plan, because the app was unreachable and blocked the live probes. Recorded in the research note.
