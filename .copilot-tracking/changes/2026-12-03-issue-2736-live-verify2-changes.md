---
title: Issue 2736 live verify2 changes
ms.date: 2026-12-03
---

## Changes

* `src/core/src/zava_forward/core/chat_panel.py`: the case-chat rules fallback now also runs after `reference-contract` and `isolation-withheld` withholds; `PARTIAL_REFERENCE_LIMITATION` accepts "the complete <document noun>" for a cited partial reference.
* Regression tests in `src/core/tests/test_reference_grounding.py`.
* Research note `docs/reference/research/issue-2736-live-verify2-2026-12-03.md` with evidence under `docs/reference/research/2026-12-03-issue-2736-live-verify2/`; index and log entries.

Tier FULL (src change). The local full gate is left to the coordinator.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Revision 0000314 live | Proven | Healthy revision, 100% traffic |
| General question not withheld | Not met live; fixed locally only | Withheld `reference-contract` on case chat; test added |
| Safety question not withheld | Not met live; fixed locally only | `isolation-withheld`; rules fallback test |
| Multi-agent question answered | Proven | Funding agent, 8 sources |
| Read saved document on all grounded sources | Unproven in this run | No saved document grounded; proven on 0000313 earlier |
| invoke_agent spans, model, tokens, no failures | Proven for invoke_agent; 3 chat spans failed, cause unproven | App Insights queries |
| Staff grounding vs 2/6 baseline | 0 of 6 (below baseline); SG-003 still withheld | `staff-grounding-live-rerun-summary.json` |
| Raw model replies, cause of live isolation withhold | Unproven | Not retained |

## Validation

* `PYTHONPATH=src:tests python3 -m unittest tests.test_reference_grounding tests.test_chat_panel tests.test_chat_case_answers tests.test_chat_routing -q` from `src/core`: pass (31 and 114 tests).
* ruff check and format pass; mypy shows the same 3 environmental errors as before the change. Full core suite exceeded the time cap and was not completed; the coordinator runs the gate.
* Fix is not deployed; live after-state unproven.
