---
title: Issue 2737 review - latency budget and empty-answer naming
description: Single post-implementation review of the r324 follow-up changes
ms.date: 2026-12-03
---

Execution: self-review of the exact diff, once. Outcome: conformant with open follow-ups.

## Checked

* Gates: no change to isolation-withheld, unsupported-claims or `ai_prompts.py`. The new note text is appended only after the withheld decision, in the `reference-contract` case.
* Budget: the first agent always runs; a skipped agent is recorded in `sub_agent_failures` and named. The repair call is skipped only past 20 s. A single slow call can still exceed 40 s (residual risk, recorded).
* The `reference-contract` withhold with `output_capped` can still turn into a rules answer; naming applies only if it stays withheld.
* Tests: 86 chat-panel and 42 grounding tests pass; ruff clean; mypy errors are unchanged from the base tree.
* Disclosure: an early edit preceded the `implement-start` witness; the changes record states it.

## Routed findings

* Live fix unproven (needs deployment, not allowed here).
* SQL transactions per ledger call are the real latency source; own work item.
* 0122 empty-answer cause unproven; needs content-free logging.
