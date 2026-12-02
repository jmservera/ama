---
title: Issue 2741 live phase details
description: Step details for the briefing fix
ms.date: 2026-12-02
---

## Phase 1

* `ai_prompts.PROMPTS["briefing"]`: system text forbids greeting, introduction and closing remark, requires one sentence per case in the given order naming the address, and forbids combining cases. User text stays `{facts}` (task contract and the prompt bounds test stay valid).
* `store.briefing` facts line: `{id} | {address} | {resident}: {stage}, {days} days in stage, {n} open safety issues. {status}`.

## Phase 2

* `ai_tasks.briefing_items(statements, cases, withheld)` returns `(items, dropped)`.
  * Case refs: ids in citations and unresolved markers, bare case-id markers (moved out of `unresolved`), and cases whose address appears in the text.
  * Drop a statement with no case ref and no resolved citation.
  * Tidy text: remove commas that precede other punctuation.
  * Add matched citations for Stage, Days in stage, Address and Open safety issues when the text states the fact and the record agrees; skip any label that holds a withheld value.
  * Flag unresolved: a days figure not equal to any referenced case's days; the word safety with no referenced case holding an open safety issue.
* `store.briefing`: for `source == "ai"` and statements present, replace statements and text; set `dropped_items`. Rules statements get `case_refs`.

## Phase 3

* `app.js` `paint`: per statement an "Open case" link list from `statement.case_refs`; when `ai` and no statements remain, show a message that no statement had a checked source and name the rules-and-templates control.

## Phase 4

* Core tests: `briefing_items` cases (greeting dropped, bare id becomes case ref, matched citations, days mismatch flagged, tidy punctuation); `store.briefing` with scripted model (api `test_ai_tasks.py`, both stores) for the greeting and per-item sources; rules statement `case_refs`.
* UI: assertion in an existing api test that reads `app.js` for the `case_refs` rendering (follow the existing pattern in `test_ui_support.py`).

## Amendments from critique (see critique file)

* Shaping happens inside `finish` via `item_facts`; matched facts go in `matched_sources`; top-level verified unchanged; local Playwright render proof added.
