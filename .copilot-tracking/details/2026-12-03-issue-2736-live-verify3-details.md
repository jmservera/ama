---
title: Issue 2736 verify3 details
ms.date: 2026-12-03
---

Phase 2: in `chat_panel.py` add `isolation-withheld` to the withhold reasons that fall back to `_rules_answer`; log which isolation gate (reply or citation) fired and the match length, never the value. Tests in `src/core/tests/test_reference_grounding.py`; run `test_ai_eval.py` (chat_evaluation must pass). Tier: FULL (src change); the coordinator runs the gate.
