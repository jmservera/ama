---
title: Issue 2736 live verification of demo revision 0000317
description: Gate, scope, match length and field read live for the withheld safety question, the colliding field, the isolation-safe fix and the staff grounding causes
ms.date: 2026-12-03
---

Refs #2736. Synthetic demo, desktop only, resource group `ama`, owner decisions of 2026-11-18. Credentials were read at runtime and never printed. No Azure resource was created or changed. The questions were asked through a Playwright browser session signed in as the test user.

## Safety question on revision 0000317

Revision `ca-cutover-test-demo-api--0000317` (image `bb6d6024f`) was healthy with 100% traffic. As the test user, the general skill was asked "What is blocking this case?" on ZF-2025-0122 and ZF-2025-0148 at 04:23Z. Both replies were `withheld` / `isolation-withheld`. The container log lines ([container-gate-log-lines.txt](./2026-12-03-issue-2736-live-verify5/container-gate-log-lines.txt)) are now readable on both cases:

`gate=citation scope=other-case match_len=7 field=nomination_records.n.corrections.n.raised_by`

## Colliding field

Proven. The gate is the citation gate (the text of the cited workflow sources, not the model reply), the matched value belongs to another case, it is 7 characters long and it sits at `raised_by` of a nomination correction. The closed vocabulary at that field is `Resident`, `Representative` and `Officer` (`CORRECTION_RAISERS`); only `Officer` has 7 characters. `raised_by` is an intake field, so the whole field counted as a high-sensitivity path and the role label `officer` counted as a withheld value. Workflow source text such as "the named officer" contains it, so every safety question on a case with those sources withheld. The value itself was never printed or read; the length and field path come from the log, and the label identity follows from the vocabulary.

## Fix

`projection.py` now skips a value that equals a closed role label at a `raised_by` leaf, in both `withheld_case_values` and `out_of_scope_values`. A name, free text or any other path stays withheld; thresholds, gates and visibility projection are unchanged. A test shows `officer` is dropped while another person's name at the same field is kept.

## Staff grounding, 0 of 6 against 2 of 6

Cause 1 (product, fixed): SG-003 "Is the BSI overview the full PAS 2035 standard?" on a case matched the `pas2035` intent through the name "PAS 2035", so the chat returned the fixed case-rule message instead of the grounded reference answer. The judge named exactly that on SG-003. `reference_standard_question` now keeps a question that names a standard, overview, annex, licensed text or clauses, and no sign-off, coordinator, design-version or retrofit-assessment wording, out of rules-first routing. The test fails without the change and passes with it.

Cause 2 (harness, not fixed): the baseline 2 of 6 judged saved typed outputs that carried full typed citations and hashes. The live API returns citation text only, and the live candidate is rebuilt from it, so the judge reports missing citation metadata on every item. That gap belongs to the comparison, not to the chat. Also the live model adds claims (an assumed EPC rating on SG-002 from the one-letter case fact). Revision 0000317 differs from 0000316 only in logging, so the verify4 judge result (0 of 6) still describes the unfixed code; a new judge run on the fixed code needs a deploy and a throwaway evaluator and was not made.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Revision 0000317 live from main bb6d6024f | Proven | Revision list, image tag |
| Safety question asked on 0122 and 0148 | Proven | Both `isolation-withheld` |
| gate, scope, match_len, field read | Proven | Log lines file |
| Colliding field identified | Proven (field path and length live; label from vocabulary) | `raised_by`, 7 characters |
| Cause fixed without weakening isolation | Proven locally | New test; isolation tests unchanged |
| `chat_evaluation` passes | See changes record | Local run |
| Staff grounding cause investigated | Proven for SG-003 and the harness gap | Judge text, routing test |
| Staff grounding back to 2 of 6 or better live | Unproven | Needs deploy and a judge run |
| Fix live on the demo | Unproven | No push; the coordinator deploys |
