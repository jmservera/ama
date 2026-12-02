---
title: Issue 2741 live research - My Cases briefing
description: Evidence for greeting-as-item, missing sources and wrong content in the My Cases briefing
ms.date: 2026-12-02
---

## Scope and disposition

* Task: issue #2741, My Cases briefing (synthetic demo, desktop only).
* Research disposition: executed (in progress at opening). Findings follow.

* Disclosure: the code orientation reads (store.briefing, ai_tasks, ai_prompts, app.js aiBox) happened after the `research-open` witness call; the live capture followed.
* Planning Readiness: Ready.

## Live reproduction (2026-12-02, ca-cutover-test-demo-api, signed in as the demo programme manager)

Evidence in `.copilot-tracking/evidence/2026-12-02-issue-2741/` (`before-briefing-default.json`, `before-briefing-workflow.json`, `before-cases.json`, `before-briefing.png`, script `live_briefing.py`; credential read at runtime only, nothing printed).

* F1 greeting as item. The AI briefing statements are `Good morning.` (no citations), then three long sentences. The prompt (`ai_prompts.PROMPTS["briefing"]`) asks for "a friendly three-sentence morning briefing", and `ai_tasks.statement_sources` turns every sentence into a list item, with no filter for non-claims.
* F2 no sources. Every item shows `Sources used (0)`. The model cited with bare case ids (`unresolved: ['ZF-2025-0122']`) instead of `[[ID: Stage: ...]]` labels, so `resolve` rejected them. Top-level `verified` is false, so "Use this draft" is disabled.
* F3 content versus case data (`before-cases.json`). The numbers (372, 253, 217, 215 and 116 days), addresses and stages match the case records. The defects are structural: the item for three cases merges them in one sentence with no per-case source; item 2 reads "The safety issue with one open safety concern is at ..." (garbled); the draft names 5 of the 8 cases it says it covers; stray punctuation (`work,,.` and `(116 days),.`); and the facts sent to the model carry no address or open-safety count, so the model infers them from the status text. Karen Lawson in the text is the recorded `waiting_on` person, not the resident (resident is Angela Dunn).
* F4 rules path. `?mode=workflow` returns three items with resolved citations (`ZF-2025-0122: Stage: ...`, `Days in stage: ...`); the UI links each citation to `#/case/<id>`. The rules path has no greeting.
* F5 UI. `app.js` `aiBox` renders every statement with a "Sources used (n)" disclosure, and links a citation to the case only when it starts with a known case id. It has no per-item open-case link independent of citation resolution, and no explanation when a statement had no checked source.
* F6 telemetry. `briefing` is a registered AI task (`telemetry.py`, `ai_registry`); the change keeps the `run_text_task` call and `ai_run` audit unchanged.

## Acceptance criteria (issue #2741 has no ticked boxes; the body states five)

* A1 no greeting as an item. Live defect reproduced (F1). Proof after the fix: unit tests with a scripted model. A live "after" run needs a redeployed image; deploying is a change to the Azure estate that this brief does not authorise, so the live after-state is unproven.
* A2 each item cites sources with openable references. Live defect reproduced (F2). Proof: unit tests; UI regression in `src/api` tests.
* A3 content matches case data. Partly: figures match (F3); structure fixed by prompt and server-side checks.
* A4 regression tests. Added.
* A5 telemetry keeps working. Existing telemetry tests plus the unchanged dispatch path.

## Design

* Prompt: no greeting, one sentence per case, address named, facts carry address and open-safety count.
* `ai_tasks.briefing_items`: per statement derive case references (ids in markers, plus addresses in the text); drop statements with no case reference and no resolved citation (greetings and closers); tidy stray punctuation; attach server-matched citations (`Stage`, `Days in stage`, `Address`, `Open safety issues`) only when the statement text states them and the record agrees; turn a bare case id marker into a case reference; flag a days figure or a safety claim that the referenced cases do not support.
* `store.briefing` applies it to AI statements and adds `case_refs` to rules statements.
* `app.js`: per-item "Open case" links from `case_refs`, a derived-source note, and an explicit message when no item had a checked source.
