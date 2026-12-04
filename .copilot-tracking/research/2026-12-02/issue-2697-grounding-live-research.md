---
title: Research, rules fallbacks carry no reference citations (issue 2697 remainder)
date: 2026-12-02
---

Disposition: executed. Planning Readiness: Ready.

## Findings

* Rules answers in `src/core/src/zava_forward/core/chat_panel.py` `_ask` come from three places: the `rules_first` branch (`decision-rules`), the abstain or `regulatory-output-guard` withhold fallback (`decision-rules-fallback`) and the no-model `FALLBACK` branch. All build `sources` only from `case_facts` and `WORKFLOW_RULES`, so every citation is a case record, decision rule or workflow rule.
* The grounding popup (#2693) opens only citations whose `source_kind` is `regulatory-reference` (`reference/<id>` keys), so it never opens on those answers.
* `ReferenceGrounding.__call__(capability, question)` returns a bundle limited to `TOPICS[capability]` allowed sources; `attach_snapshot` converts it to `reference/<id>` citations with locators `/api/law/provisions/<id>` and content hashes. The model path already uses the bundle; `visible_notice` adds the reference notice.
* The receipt (`_receipt`) is returned as `consumption`; `chat.js` `usageNote` renders the footer.

## Decisions

* Add one grounding step after the rules branches: for an answer from `workflow-only` with a string skill in `TOPICS` and a configured provider, attach up to three reference sources through `attach_snapshot`, keep case citations, add the reference notice.
* Receipt gets `grounding_sources` (reference ids) and `grounding_store` (id to source content hash), also filled for model answers that cite references.
* Withheld, refused, consent and gap-check paths are untouched.

## Acceptance criteria (from the owner goal; the issue has no checkboxes)

* C1 rules fallbacks carry reference citations for allowed topics.
* C2 receipt fields grounding_sources and grounding_store.
* C3 chat footer shows them.
* C4 case citations, safety withholds, human-review boundaries preserved.
* C5 focused tests, ruff, mypy.
* C6 live proof on the demo app: cannot be proven in this worktree because the change is unpushed and not deployed; see the research note.
