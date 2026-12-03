---
title: Issue 2741 research - record-matched citations for briefing items
description: Evidence for attaching record-matched citations to AI briefing statements
ms.date: 2026-12-03
---

## Scope and disposition

* Task: issue #2741 finding 1 of [issue-2741-live-verify-2026-12-03.md](../../docs/reference/research/issue-2741-live-verify-2026-12-03.md) (model citations 0 of 3). That note lives on a sibling branch (commit `3d92af5de3`) and is cited, not copied. Synthetic demo, desktop only.
* Research disposition: executed. Planning Readiness: Ready.

## Evidence

* Live (revision 0000313, 2026-12-03, sibling note): every AI statement showed "Sources used (0)" and `citations` empty; `matched_sources` held 10, 4 and 1 record facts. The model did not emit accepted `[[ID: label]]` markers.
* Code: `ai_tasks.briefing_items` builds `matched_sources` (Stage, Days in stage, Address, Open safety issues) only from facts the statement text states and the record confirms. It keeps them apart from `citations` (model-declared and resolved by `resolve`). `finish` copies statements through withheld-value filtering (`stmts`), so any new list on a statement is already projection-filtered if it is `citations`.
* UI (`app.js`): "Sources used (n)" lists `citations`; `matched_sources` render under "Found in the case record, not cited by the AI".
* Top-level `verified`, `citations` and the review record come from model markers via `analyse`; `briefing_items` does not touch them.
* Frozen prompt: `ai_prompts.PROMPTS["briefing"]` is part of the release binding hash and held-out freeze tests; it must not change.

## Constraint analysis

* A record match shows the statement's stated fact equals the record. It does not show the statement as a whole is correct, and the model did not cite it. Promoting a match to `citations` is honest only if the origin is labelled and statements carrying `unresolved` flags are not promoted.
* Top-level `verified` stays false when the model cites nothing, so review gating is unchanged.

## Options

* A. Prompt change to force markers: rejected (frozen text).
* B. Promote `matched_sources` to `citations` for statements with no model citation and no unresolved flag, add `citation_basis` (`model`, `record_match`, `none`), and make the UI say so. Chosen.
* C. Leave as is: does not meet "each item cites its sources".

## Acceptance criteria (issue body, no ticked boxes)

* No greeting; sources with openable references; content matches case data; regression tests; telemetry. Live after-state needs a redeploy and release re-authorisation, which the brief does not authorise (no production changes), so live criteria stay unproven after this change; the pre-change live results are in the sibling note.
