---
title: Issue 2736 isolation gate collision on an ordinary upload reason
description: Live regression on revisions 0000322 and 0000323 where chat withheld most answers, the colliding six-letter reason value, the narrow gate fix and a per-criterion table
ms.date: 2026-12-03
---

Refs #2736. Synthetic demo, desktop only, resource group `ama`, owner decisions of 2026-11-18. Credentials were read at runtime by scripts kept outside the repository; none was printed. No Azure resource was created or changed, and no deploy was made by this worker. Working records: [research](../../../.copilot-tracking/research/2026-12-03-issue-2736-live-isolation-reason-research.md), [changes](../../../.copilot-tracking/changes/2026-12-03-issue-2736-live-isolation-reason-changes.md).

## Cause

Live gate lines on revisions 0000322 and 0000323 read `reason=isolation-withheld gate=citation scope=other-case match_len=6 field=document_history.n.reason/documents.n.reason` (see the [issue 2737 live verification](./issue-2737-live-verify-2026-12-03.md)). A scan as the test user of all 443 cases (`view=all`, values aggregated, nothing printed except counts) found one free-text upload reason in the stored documents and document history of 4 to 12 characters other than `new` (3 characters, below the gate's four-character floor): the word `review`, on case ZF-2025-0029, uploaded 2026-12-03 at 07:37 UTC with source `zf-2025-survey`, version `v2`. It was added after revision 0000319 by an earlier live test upload; the gate code did not change between 0000319 and 0000322 (git history of `chat_isolation.py` and `projection.py` holds only the diagnostic placeholder edit and the role-label skip). The other-case gate treats a `reason` leaf as sensitive and matches values of seven characters or fewer as whole words, so the ordinary word `review` in any citation text withheld the answer.

## Fix

`projection.py` skips a one-word, alphabetic upload reason of at most six letters at `documents.*.reason` and `document_history.*.reason`, in both the other-case collector and the own-case collector. Multi-word reasons, longer words and the same word at any other leaf stay withheld. The live record was not edited.

## Tests

`src/core/tests/test_reference_grounding.py`: a unit test (`review` and `Review` skipped; a seven-letter word and a multi-word reason withheld, own-case and other-case) and a chat test (an answer containing `review` is allowed while another case holds that reason; an answer repeating a multi-word reason from another case is still `isolation-withheld`). Both fail without the change.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Find what changed since 0000319 | Proven | Data change (upload reason `review`, 07:37 UTC) with unchanged gate code; git log and live scan |
| Identify the colliding six-character value | Proven | `review` on ZF-2025-0029, only 6-character upload reason in 443 cases |
| Narrow fix keeping real cross-case leaks withheld | Proven locally | Regression tests; multi-word and seven-letter reasons still `isolation-withheld` |
| Re-run the multi-agent question live | Unproven | Needs the fix deployed; the worker does not deploy |
| Re-run the SG items live | Unproven | Same; the pre-fix live result was 0 of 6 |
