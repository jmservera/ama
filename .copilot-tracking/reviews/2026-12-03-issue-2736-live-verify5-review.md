---
title: Issue 2736 verify5 review
ms.date: 2026-12-03
---

Review executed once. Outcome: conformant with follow-ups.

* Isolation: the exemption is exact-match on a closed vocabulary at one leaf; names and free text at `raised_by` stay withheld (tested).
* Routing: only `pas2035`-intent questions with reference-document wording and no sign-off wording skip rules-first; sign-off questions still get the rules (existing tests pass).
* Secrets: none in artifacts; log lines carry length and field path only.
* Follow-ups: 1. deploy and re-ask the safety question, expect an answer; 2. rerun the staff grounding judge on the fixed code; 3. expose typed citation metadata to the live candidate harness.
