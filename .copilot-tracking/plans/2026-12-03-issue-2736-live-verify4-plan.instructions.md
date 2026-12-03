---
title: Issue 2736 verify4 plan
ms.date: 2026-12-03
applyTo: "**"
---

Phase 1: make the isolation gate diagnostic survive log redaction: `withheld_match` returns scope, match length and field paths as separate short tokens; `chat_panel` logs `gate=%s scope=%s match_len=%s field=%s`; `projection.withheld_value_fields` names key paths only.
Phase 2: update `test_reference_grounding.py` and add a redaction-filter test. Run `src/core` targeted tests, `src/api` `test_ai_tasks` (`chat_evaluation`), mypy and ruff.
Phase 3: research note, changes record with per-criterion table, review, commit. Tier: FULL (src change); the coordinator runs the gate.
