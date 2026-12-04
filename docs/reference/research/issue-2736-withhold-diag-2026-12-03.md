---
title: Issue 2736 content-free withhold diagnostic and typed citation metadata
description: Live SG-005 probe on revision 0000321, the withhold diagnostic and typed citation metadata added to the chat panel, tests and a per-criterion table
ms.date: 2026-12-03
---

Refs #2736. Synthetic demo, desktop only, resource group `ama`, owner decisions of 2026-11-18. Credentials were read at runtime by a script and never printed; the probe script was a temporary file and is deleted. No Azure resource was created or changed. Working record: [research](reports/2026-12-04/tracking-retirement/evidence/research/2026-12-03-issue-2736-live-withhold-diag-research.md).

## Live baseline

Revision `ca-cutover-test-demo-api--0000321` (image `9f3102789`, the head of `main`) serves 100% of traffic. As the test user, the SG-005 question ("Please explain what the resident-coordination references can and cannot tell us.") was asked six times in fresh general threads at about 08:25 UTC.

* All six replies were `kind=withheld` with `withhold_reason=isolation-withheld`. None was an `unsupported-status` or `regulatory-output-guard` withhold, so the intermittent pair the owner saw is not what this prompt produces on the live build right now.
* The deployed log line shows why diagnosis was hard: `chat-withheld ... gate=<withheld> scope=<withheld> field=<withheld>` for every non-isolation reason. The diagnostic filter drops any argument that is not a short token, and the placeholder `-` is not one. The same lines carried no count of unsupported tokens and no guard category.
* The deployed build has no `withhold_diagnostic` and no typed citation block, as expected; the live probe shows `diag: null` on the withheld replies.

## Change

* `withhold_diagnostic` in `chat_panel.py` records the gate (the existing reason code), the number and class (`number`, `status`) of unsupported tokens, the output-guard violation categories, the reply length and the completion tokens. Only integers and fixed names are stored; token values, reply text and guard reason text are never copied. It is kept on the receipt (`consumption.withhold_diagnostic`, so also in the `chat.turn` audit receipt) and appended to the `chat-withheld` log line as `unsupported= classes= guard= reply_chars= out_tokens=`.
* The default placeholders for the isolation fields are now `none` instead of `-`, so the log filter no longer turns `gate`, `scope` and `field` into `<withheld>` on non-isolation withholds.
* Each regulatory-reference citation now carries `reference`: `source_id`, `version`, `content_hash`, `authority_type`, taken from the retrieved bundle. Case-record, decision-rule and workflow citations are unchanged.
* `unsupported_claims`, the isolation checks and the frozen prompts are not touched.

## Tests

Regression tests are in `src/core/tests/test_reference_grounding.py`: the diagnostic for `unsupported-status`, `unsupported-number-and-status` and `regulatory-output-guard` (gate, count, class and category present; the planted words and figure absent from the receipt and log), the redacted log line for an isolation and an unsupported withhold (no `<withheld>` placeholder), and the typed `reference` block equal to the bundle's values. 213 core chat tests, 102 api chat tests and the agents `chat_eval` tests pass; `ruff check` is clean and `mypy` shows the 3 baseline errors from missing telemetry packages.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Retain a non-sensitive diagnostic (gate, token count) for chat withholds | Proven locally | Receipt, audit receipt and log line; tests assert no reply text or token value |
| Diagnostic visible in live logs | Unproven | Needs a deploy of this commit; the worker does not deploy |
| Typed citation metadata (version, hash, authority) on the live citation | Proven locally | `reference` block test; live check needs the deploy |
| `unsupported_claims` and isolation gates not loosened; frozen prompts unchanged | Proven | Diff touches `chat_panel.py`, two `"-"` placeholders in `chat_isolation.py` and tests only |
| Intermittent SG-005 unsupported-status and guard withholds explained | Unproven | Live SG-005 is 6 of 6 `isolation-withheld` now; the new diagnostic is what will name the intermittent cases once deployed |
| Staff grounding eval improves live | Unproven | Needs the deploy and an external judge rerun |
| Throwaway resources deleted | Proven (none created) | Temporary probe script removed |

## Follow-ups

* Deploy and read the new `chat-withheld` lines for SG-005.
* Diagnose the SG-005 `isolation-withheld` collision (field path now readable in the log) without loosening the gate.
