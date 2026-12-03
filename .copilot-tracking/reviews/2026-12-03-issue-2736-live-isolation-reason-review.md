---
title: Issue 2736 isolation reason review
ms.date: 2026-12-03
---

Review executed once. Outcome: conformant with follow-ups.

* Diff touches `projection.py`, one test file and knowledge-base files; no gate threshold, matching rule or prompt changed.
* Isolation preserved: multi-word reasons, words of seven or more letters, names and the same word at other leaves stay withheld (tests).
* Residual risk: a one-word reason of six letters or fewer that is itself sensitive is no longer withheld; accepted in the critique.

## Follow-ups

1. Deploy and re-run the multi-agent question and the six staff-grounding items live (unproven here).
2. The `reference-contract` withhold on the multi-agent question is a separate cause.
