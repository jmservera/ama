---
title: Issue 2736 live verification of demo revision 0000316
description: Live safety-question withhold on revision 0000316, why the gate diagnostic was unreadable, the redaction-safe replacement, and the staff grounding rerun
ms.date: 2026-12-03
---

Refs #2736. Synthetic demo, desktop only, resource group `ama`, owner decisions of 2026-11-18. Credentials were read at runtime and never printed. The throwaway Foundry evaluator version `zava-sg-v4-2736` and its eval were deleted after the grounding run.

## Safety question on revision 0000316

Revision `ca-cutover-test-demo-api--0000316` (image tag `a5925af46`) was healthy with 100% traffic. As the test user, the general skill was asked "What is blocking this case?" on ZF-2025-0122 and ZF-2025-0148 (cases that withheld before). Both were withheld (`isolation-withheld`) at 03:49Z and 03:50Z. So the withhold is still present on this data.

The container log line is recorded in [container-gate-log-lines.txt](./2026-12-03-issue-2736-live-verify4/container-gate-log-lines.txt): `chat-withheld skill=general reason=isolation-withheld gate=<withheld>`. The shipped diagnostic (`gate=reply other-case match_len=N`) never reached the log. The diagnostic redaction filter (`diagnostic_logging._safe_arg`) keeps only token-like string arguments; a string with spaces is replaced whole by `<withheld>`. The earlier unit test used `assertLogs` without the filter, so it passed.

## Colliding field

Not proven. The reply text and matched value are not retained, and the hidden fields of other cases are not visible to the test role. A scan of the 50 cases the test role can read found short whole-field values on high-sensitivity paths (`officer`, `invoice`, `received`, `digital`, `exit`, `template`, `complaint`), which fits the mechanism of issue 2736 (a short ordinary word stored as an entire field value matches a model sentence), but none could be tied to the withhold, and an answered Funding evidence reply on the same case contained none of them. Isolation was not weakened: no threshold, projection or gate behaviour changed.

## Fix in this commit

The diagnostic is now redaction-safe: `gate=reply|citation scope=own-case|other-case|tool-like|none match_len=N field=<key.path/...>`. The field is key names only (list items shown as `n`), at most three paths, never a value. A new test installs the real redaction and asserts the line stays readable and the value is absent. Once deployed, one safety question on ZF-2025-0122 names the scope, the length and the colliding field.

## Staff grounding with case context

Six items asked live in the case chat on ZF-2025-0122, judged by gpt-6.2-sol through a fresh evaluator version ([summary](./2026-12-03-issue-2736-live-verify4/staff-grounding-live-rerun-summary.json)). Baseline `staff_grounding_typed_reassessment_v1.json`: 2 of 6. Result: **0 of 6**, as on 0000315. SG-001 to SG-005 answered and SG-006 abstained; the judge cites missing citation metadata and hash, an assumed EPC rating, an unsupported case-status message on SG-003, and attributions beyond the sources. Candidate citation metadata is a trimmed text of the cited sources, so this is a floor. Postcodes in retrieved context were replaced by a marker because the privacy guard rejects them.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Revision 0000316 live from main a5925af46 | Proven | Revision list, image tag |
| Safety question withholds on a case that withheld before | Proven (still withheld) | 0122 and 0148, `isolation-withheld` |
| Gate log line read | Proven, value unreadable | `gate=<withheld>` due to log redaction |
| Colliding field identified | Unproven | Needs the fixed diagnostic deployed |
| Isolation not weakened, `chat_evaluation` passes | Proven locally | `test_ai_tasks`, `test_ai_consumption_api` (141) and 229 core chat tests pass; no threshold change |
| Staff grounding vs 2 of 6 | Proven below baseline | 0 of 6 |
| Fix live | Unproven | Not deployed (no push); the coordinator deploys |
