---
title: Issue 2600 round 3 research (2026-12-01)
ms.date: 2026-12-01
---

Disposition: executed (targeted live re-probe); rounds 1 and 2 are reused for dispatch, role decision, Read with AI and spans. Planning Readiness: Ready.

## Opening state

* `ca-cutover-test-demo-api` latest and latest ready revision `ca-cutover-test-demo-api--0000289`, image tag `57a1f985e` (the commit that added the content-free priority `validation_failure` code).
* Open question from round 2: why priority output fails validation. This round reads `validation_failure` live.

## Live observations (19:55 to 20:20 UTC)

* The app hung from about 19:47 (replica Running but requests timed out for over 15 minutes) and recovered on a new revision `0000290`, image `fbb4b1b43` (deployed by the coordinator, not by this loop). Resident app returned 200 throughout.
* Priority probe as the Programme Manager (`.copilot-tracking/evidence/2026-12-01/issue-2600-live-r3/probe.py`, `diag2.py`; credentials read at runtime): three calls, each HTTP 200, `source: template`, `validated: false`, `validation_failure: no_cited_items`, `release_denied: false`, 355 to 390 completion tokens, `dropped_uncited: 0` (recorded only for validated runs), `ai_output: null`.

## Finding (defect)

`no_cited_items` means no model item had citations resolving against `ai_tasks.source_labels`, or more than n items came back. `Store.ai_priority` builds the prompt from `_facts` prose ("Stage: X for N days. Waiting on ...") and, unlike every other task (`run_text_task` appends `ai_tasks.cite_instruction(sources)`), never lists the citable labels. The system prompt tells the model to copy cites "exactly from that case's citable facts", but no such list is in the prompt, so labels such as `Stage: Waiting for block programme` or `Days in stage: 26` cannot be copied reliably. Likely cause of every drop; the count of items returned versus dropped is not observable, so this is the strongest hypothesis, not a proven cause.

## Options

1. Append a priority-specific citable-label block in `Store.ai_priority` (the same labels `resolve` accepts). Chosen: no prompt constant changes, so `prompt_version` and the provisioned release records stay valid; no validation or privacy rule loosens.
2. Edit `PROMPTS['priority']`: rejected, changes `prompt_version` and would invalidate the release record.
3. Loosen `resolve`: rejected, weakens the citation control.

Role decision, Read with AI and spans from earlier rounds are unchanged.
